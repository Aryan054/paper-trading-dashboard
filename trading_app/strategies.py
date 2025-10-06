# trading_app/strategies.py
import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

def calculate_signals(df, strategy_name, params):
    """
    Applies a specified trading strategy to the DataFrame and adds buy/sell signals.
    Expects df to have a 'Close' column.
    Returns the DataFrame with new strategy-specific columns and 'buy_signal', 'sell_signal'.
    """
    df['buy_signal'] = False
    df['sell_signal'] = False
    
    if strategy_name == 'sma_crossover':
        short_window = params.get('short_window', 50)
        long_window = params.get('long_window', 200)
        
        df['SMA_Short'] = df['Close'].rolling(window=short_window).mean()
        df['SMA_Long'] = df['Close'].rolling(window=long_window).mean()
        
        # Generate signals
        df['buy_signal'] = (df['SMA_Short'] > df['SMA_Long']) & \
                           (df['SMA_Short'].shift(1) <= df['SMA_Long'].shift(1))
        df['sell_signal'] = (df['SMA_Short'] < df['SMA_Long']) & \
                            (df['SMA_Short'].shift(1) >= df['SMA_Long'].shift(1))
                            
    elif strategy_name == 'rsi_momentum':
        window = params.get('window', 14)
        buy_threshold = params.get('buy_threshold', 30)
        sell_threshold = params.get('sell_threshold', 70)
        
        rsi_indicator = RSIIndicator(close=df['Close'], window=window)
        df['RSI'] = rsi_indicator.rsi()
        
        # Generate signals
        df['buy_signal'] = (df['RSI'] < buy_threshold) & (df['RSI'].shift(1) >= buy_threshold)
        df['sell_signal'] = (df['RSI'] > sell_threshold) & (df['RSI'].shift(1) <= sell_threshold)

    elif strategy_name == 'bollinger_bands':
        window = params.get('window', 20)
        window_dev = params.get('window_dev', 2)

        bb_indicator = BollingerBands(close=df['Close'], window=window, window_dev=window_dev)
        df['BB_Upper'] = bb_indicator.bollinger_hband()
        df['BB_Lower'] = bb_indicator.bollinger_lband()
        df['BB_Middle'] = bb_indicator.bollinger_mband()
        
        # Generate signals (Mean Reversion)
        # Buy when price crosses below lower band
        df['buy_signal'] = (df['Close'] < df['BB_Lower']) & (df['Close'].shift(1) >= df['BB_Lower'].shift(1))
        # Sell when price crosses above upper band
        df['sell_signal'] = (df['Close'] > df['BB_Upper']) & (df['Close'].shift(1) <= df['BB_Upper'].shift(1))

    # Drop any rows with NaN values created by rolling windows (e.g., at the start)
    df = df.dropna().reset_index(drop=True)
    return df