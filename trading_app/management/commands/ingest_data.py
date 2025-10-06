import yfinance as yf
from django.core.management.base import BaseCommand
from trading_app.models import StockData
from datetime import datetime
import pandas as pd

class Command(BaseCommand):
    help = 'Ingests historical stock data from Yahoo Finance for a given symbol.'

    def add_arguments(self, parser):
        parser.add_argument('symbol', type=str, help='The stock symbol (e.g., AAPL)')
        parser.add_argument('--start', type=str, default='2020-01-01', help='Start date (YYYY-MM-DD)')
        parser.add_argument('--end', type=str, default=datetime.now().strftime('%Y-%m-%d'), help='End date (YYYY-MM-DD)')

    def handle(self, *args, **kwargs):
        symbol = kwargs['symbol']
        start_date = kwargs['start']
        end_date = kwargs['end']

        self.stdout.write(f"Fetching data for {symbol} from {start_date} to {end_date}...")

        try:
            df = yf.download(symbol, start=start_date, end=end_date)

            if df.empty:
                self.stdout.write(self.style.WARNING(f"No data found for {symbol} in the specified range."))
                return

            # Flatten MultiIndex columns if present
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = [c[0] if c[0] else c[1] for c in df.columns]

            # Convert all columns to lowercase
            df.columns = [str(c).lower() for c in df.columns]

            required_cols = ['open', 'high', 'low', 'close', 'volume']
            missing_cols = [c for c in required_cols if c not in df.columns]
            if missing_cols:
                self.stdout.write(self.style.ERROR(f"Missing columns in data: {missing_cols}"))
                return

            for idx in df.index:
                date_obj = idx.to_pydatetime().date()

                open_val = df.at[idx, 'open']
                high_val = df.at[idx, 'high']
                low_val = df.at[idx, 'low']
                close_val = df.at[idx, 'close']
                volume_val = df.at[idx, 'volume']

                if pd.isna(open_val) or pd.isna(high_val) or pd.isna(low_val) or pd.isna(close_val) or pd.isna(volume_val):
                    self.stdout.write(self.style.WARNING(f"Skipping {symbol} on {date_obj} due to missing data."))
                    continue

                StockData.objects.update_or_create(
                    symbol=symbol,
                    date=date_obj,
                    defaults={
                        'open_price': float(round(open_val, 4)),
                        'high_price': float(round(high_val, 4)),
                        'low_price': float(round(low_val, 4)),
                        'close_price': float(round(close_val, 4)),
                        'volume': int(volume_val),
                    }
                )

            self.stdout.write(self.style.SUCCESS(f"Successfully ingested data for {symbol}."))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error ingesting data for {symbol}: {e}"))
