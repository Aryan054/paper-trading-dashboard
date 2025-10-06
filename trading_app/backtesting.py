# trading_app/backtesting.py
import pandas as pd
from decimal import Decimal
from trading_app.models import Trade
from trading_app.strategies import calculate_signals
from django.db import transaction

@transaction.atomic
def run_backtest(symbol, strategy_name, strategy_params, historical_data_df, initial_cash=100000):
    """
    Runs a backtest on historical data using the specified strategy.
    historical_data_df should be a DataFrame with 'Close', 'Open', 'High', 'Low', 'Volume' and 'Date' (datetime index).
    Returns a dictionary with backtest results: equity curve, PnL, trades.
    """
    df = historical_data_df.copy()
    df = calculate_signals(df, strategy_name, strategy_params)

    # Initialize portfolio
    cash = Decimal(initial_cash)
    shares_held = 0
    portfolio_value = Decimal(initial_cash)
    equity_curve = []
    trades_executed = []

    # Store initial equity
    equity_curve.append({
        'date': df.index[0], # Using the index (date) as date
        'portfolio_value': float(portfolio_value),
        'cash': float(cash),
        'shares_held': shares_held
    })
    
    for i, row in df.iterrows():
        current_price = Decimal(str(row['Close'])) # Convert to Decimal for precision
        
        # Calculate current portfolio value before potential trade
        current_portfolio_value = cash + (current_price * shares_held)
        
        if row['buy_signal'] and cash >= current_price:
            # Simple assumption: buy as many shares as possible with available cash
            quantity_to_buy = int(cash // current_price)
            if quantity_to_buy > 0:
                cost = Decimal(quantity_to_buy) * current_price
                cash -= cost
                shares_held += quantity_to_buy
                trades_executed.append(Trade(
                    symbol=symbol,
                    trade_type='BUY',
                    entry_price=current_price,
                    entry_date=row.name, # Use DataFrame index for date/time
                    quantity=quantity_to_buy,
                    is_backtest=True
                ))
                # print(f"BUY {quantity_to_buy} of {symbol} at {current_price} on {row.name}")

        elif row['sell_signal'] and shares_held > 0:
            # Sell all held shares
            revenue = Decimal(shares_held) * current_price
            cash += revenue
            
            # Find the most recent open buy trade for this symbol to close it
            # This is a simplification; a full engine would match specific buys to sells
            open_trades = [t for t in trades_executed if t.symbol == symbol and t.trade_type == 'BUY' and t.exit_price is None]
            
            # For simplicity, let's just update the last open trade
            if open_trades:
                trade_to_close = open_trades[-1] # Simplistic: close the last opened trade
                trade_to_close.exit_price = current_price
                trade_to_close.exit_date = row.name
                trade_to_close.pnl = (trade_to_close.exit_price - trade_to_close.entry_price) * Decimal(trade_to_close.quantity)
            
            shares_held = 0
            # print(f"SELL {shares_held} of {symbol} at {current_price} on {row.name}")

        # Update equity curve
        current_portfolio_value = cash + (current_price * shares_held)
        equity_curve.append({
            'date': row.name,
            'portfolio_value': float(current_portfolio_value),
            'cash': float(cash),
            'shares_held': shares_held
        })

    # Save trades to DB
    Trade.objects.bulk_create([t for t in trades_executed if t.pk is None]) # Only create new ones

    # Calculate final PnL
    final_portfolio_value = cash + (current_price * shares_held) if not df.empty else initial_cash
    total_pnl = final_portfolio_value - Decimal(initial_cash)

    return {
        'equity_curve': equity_curve,
        'final_pnl': float(total_pnl),
        'trades': [
            {
                'symbol': t.symbol,
                'type': t.trade_type,
                'entry_price': float(t.entry_price),
                'exit_price': float(t.exit_price) if t.exit_price else None,
                'quantity': t.quantity,
                'pnl': float(t.pnl) if t.pnl else None,
                'entry_date': t.entry_date.isoformat(),
                'exit_date': t.exit_date.isoformat() if t.exit_date else None,
            } for t in Trade.objects.filter(is_backtest=True).order_by('entry_date') # Retrieve from DB for proper IDs
        ]
    }