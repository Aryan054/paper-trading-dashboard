# trading_app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
import pandas as pd
import yfinance as yf
from decimal import Decimal

from .models import StockData, Trade, PaperPortfolio, PaperHolding
from .serializers import StockDataSerializer, TradeSerializer, PaperPortfolioSerializer, PaperHoldingSerializer
from .strategies import calculate_signals
from .backtesting import run_backtest

class StockDataView(APIView):
    def get(self, request, symbol):
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        queryset = StockData.objects.filter(symbol=symbol)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        serializer = StockDataSerializer(queryset, many=True)
        return Response(serializer.data)

class StrategySignalView(APIView):
    def get(self, request, symbol):
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        strategy_name = request.query_params.get('strategy', 'sma_crossover')

        strategy_params = {
            'short_window': int(request.query_params.get('short_window', 50)),
            'long_window': int(request.query_params.get('long_window', 200)),
            'window': int(request.query_params.get('window', 14)),
            'buy_threshold': int(request.query_params.get('buy_threshold', 30)),
            'sell_threshold': int(request.query_params.get('sell_threshold', 70)),
            'window_dev': int(request.query_params.get('window_dev', 2)),
        }

        queryset = StockData.objects.filter(symbol=symbol)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        if not queryset.exists():
            return Response({"detail": "No historical data found for symbol/date range."},
                            status=status.HTTP_404_NOT_FOUND)

        # Select only the necessary fields
        df = pd.DataFrame(list(queryset.values(
            'date', 'open_price', 'high_price', 'low_price', 'close_price', 'volume'
        )))

        if df.empty:
            return Response({"detail": "No data available for the selected range."}, status=404)

        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.set_index('date').sort_index()
        df.rename(columns={
            'open_price': 'Open',
            'high_price': 'High',
            'low_price': 'Low',
            'close_price': 'Close',
            'volume': 'Volume'
        }, inplace=True)

        df_with_signals = calculate_signals(df, strategy_name, strategy_params)

        # Reset index to include 'date' column and format it as string
        response_data = df_with_signals.reset_index().to_dict(orient='records')

        # ✅ Fix date formatting to valid ISO string
        for item in response_data:
            if isinstance(item.get('date'), (pd.Timestamp,)):
                item['date'] = item['date'].strftime('%Y-%m-%d')
            elif isinstance(item.get('date'), str):
                try:
                    item['date'] = pd.to_datetime(item['date'], errors='coerce').strftime('%Y-%m-%d')
                except Exception:
                    item['date'] = None
            else:
                item['date'] = None

            # Replace NaN with None
            for key, value in item.items():
                if pd.isna(value):
                    item[key] = None

        return Response(response_data)



# trading_app/views.py (continued from previous code block)

class BacktestView(APIView):
    def post(self, request):
        symbol = request.data.get('symbol')
        strategy_name = request.data.get('strategy_name')
        strategy_params = request.data.get('strategy_params', {})
        start_date_str = request.data.get('start_date')
        end_date_str = request.data.get('end_date')
        initial_cash = request.data.get('initial_cash', 100000)

        if not all([symbol, strategy_name, start_date_str, end_date_str]):
            return Response({"detail": "Missing required parameters: symbol, strategy_name, start_date, end_date."},
                            status=status.HTTP_400_BAD_REQUEST)

        queryset = StockData.objects.filter(symbol=symbol, date__gte=start_date_str, date__lte=end_date_str)
        if not queryset.exists():
            return Response({"detail": "No historical data found for the specified symbol and date range."},
                            status=status.HTTP_404_NOT_FOUND)

        df = pd.DataFrame(list(queryset.values()))
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date').sort_index()
        df.rename(columns={
            'open_price': 'Open', 'high_price': 'High',
            'low_price': 'Low', 'close_price': 'Close',
            'volume': 'Volume'
        }, inplace=True)

        try:
            results = run_backtest(symbol, strategy_name, strategy_params, df, initial_cash)
            return Response(results, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": f"Backtest failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class LiveDataView(APIView):
    # This view will simulate live data, or fetch truly live data if using an external API.
    # For now, we'll fetch the most recent data from yfinance.
    def get(self, request, symbol):
        try:
            # Fetch latest data (e.g., last day or real-time)
            # For a truly live feed, you'd integrate with a WebSocket or a constantly updated source.
            # Here, we'll simulate by getting today's data or recent historical data if market is closed.
            ticker = yf.Ticker(symbol)
            live_data_df = ticker.history(period='1d', interval='1m') # Get 1-minute data for today
            
            if live_data_df.empty:
                # If market is closed or no 1m data, try for daily data
                live_data_df = ticker.history(period='1d') 
                if live_data_df.empty:
                    return Response({"detail": f"No live data found for {symbol} today."}, status=status.HTTP_404_NOT_FOUND)
            
            # Use the most recent entry
            latest_data = live_data_df.iloc[-1]
            
            # Format to match StockData model fields
            data = {
                'symbol': symbol,
                'date': latest_data.name.date().isoformat(), # Date part only
                'datetime': latest_data.name.isoformat(), # Full datetime for live
                'open_price': float(latest_data['Open']),
                'high_price': float(latest_data['High']),
                'low_price': float(latest_data['Low']),
                'close_price': float(latest_data['Close']),
                'volume': int(latest_data['Volume'])
            }
            return Response(data)
        except Exception as e:
            return Response({"detail": f"Could not fetch live data for {symbol}: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PaperTradeView(APIView):
    def get(self, request):
        # Retrieve or create the default paper portfolio
        portfolio, created = PaperPortfolio.objects.get_or_create(id=1) # Using a single portfolio for simplicity
        serializer = PaperPortfolioSerializer(portfolio)
        return Response(serializer.data)

    def post(self, request):
        symbol = request.data.get('symbol')
        trade_type = request.data.get('trade_type') # "BUY" or "SELL"
        quantity = int(request.data.get('quantity', 0))

        if not all([symbol, trade_type, quantity]) or quantity <= 0:
            return Response({"detail": "Missing required parameters: symbol, trade_type, quantity (must be > 0)."},
                            status=status.HTTP_400_BAD_REQUEST)

        portfolio = PaperPortfolio.objects.get_or_create(id=1)[0] # Ensure a portfolio exists
        
        try:
            ticker = yf.Ticker(symbol)
            live_data_df = ticker.history(period='1m', interval='1m')
            if live_data_df.empty:
                # Fallback to daily if minute data not available (e.g., after hours)
                live_data_df = ticker.history(period='1d')
                if live_data_df.empty:
                     return Response({"detail": f"Could not get current price for {symbol}."}, status=status.HTTP_404_NOT_FOUND)
                     
            current_price = Decimal(str(live_data_df.iloc[-1]['Close']))

            if trade_type == 'BUY':
                cost = current_price * quantity
                if portfolio.cash >= cost:
                    portfolio.cash -= cost
                    portfolio.save()

                    holding, created = PaperHolding.objects.get_or_create(
                        portfolio=portfolio,
                        symbol=symbol,
                        defaults={'quantity': 0, 'average_buy_price': Decimal('0.00')}
                    )
                    
                    # Update average buy price and quantity
                    total_value = (holding.average_buy_price * holding.quantity) + cost
                    holding.quantity += quantity
                    holding.average_buy_price = total_value / holding.quantity
                    holding.save()

                    # Record the trade
                    Trade.objects.create(
                        symbol=symbol,
                        trade_type='BUY',
                        entry_price=current_price,
                        quantity=quantity,
                        is_backtest=False
                    )
                    return Response({"message": f"Bought {quantity} of {symbol} at {current_price}"}, status=status.HTTP_200_OK)
                else:
                    return Response({"detail": "Insufficient cash."}, status=status.HTTP_400_BAD_REQUEST)

            elif trade_type == 'SELL':
                holding = PaperHolding.objects.filter(portfolio=portfolio, symbol=symbol).first()
                if holding and holding.quantity >= quantity:
                    revenue = current_price * quantity
                    portfolio.cash += revenue
                    portfolio.save()

                    # Record the trade (find the corresponding BUY trade if possible, or just record a new SELL)
                    # For a simple paper trade, we just record the sell.
                    # A more complex system would match buys to sells.
                    Trade.objects.create(
                        symbol=symbol,
                        trade_type='SELL',
                        entry_price=current_price, # Selling price is the 'entry' for the sell record
                        quantity=quantity,
                        is_backtest=False
                    )
                    
                    holding.quantity -= quantity
                    if holding.quantity == 0:
                        holding.delete() # Remove holding if all sold
                    else:
                        holding.save() # Update remaining quantity

                    return Response({"message": f"Sold {quantity} of {symbol} at {current_price}"}, status=status.HTTP_200_OK)
                else:
                    return Response({"detail": "Insufficient shares to sell or no holding for this symbol."}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"detail": "Invalid trade_type. Must be 'BUY' or 'SELL'."}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"detail": f"Paper trade failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PaperTradesHistoryView(APIView):
    def get(self, request):
        queryset = Trade.objects.filter(is_backtest=False).order_by('-entry_date')
        serializer = TradeSerializer(queryset, many=True)
        return Response(serializer.data)
    


