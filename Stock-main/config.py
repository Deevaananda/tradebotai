import os
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class TradingConfig:
    EXCHANGES = {
        'NASDAQ': {
            'suffix': '',
            'timezone': 'America/New_York',
            'market_hours': {'open': '09:30', 'close': '16:00'}
        },
        'NSE': {
            'suffix': '.NS',
            'timezone': 'Asia/Kolkata',
            'market_hours': {'open': '09:15', 'close': '15:30'}
        },
        'HKEX': {
            'suffix': '.HK',
            'timezone': 'Asia/Hong_Kong',
            'market_hours': {'open': '09:30', 'close': '16:00'}
        }
    }
    
    RSI_PERIOD: int = 14
    MACD_FAST: int = 12
    MACD_SLOW: int = 26
    MACD_SIGNAL: int = 9
    SMA_SHORT: int = 20
    SMA_LONG: int = 50
    BB_PERIOD: int = 20
    BB_STD: int = 2
    
    NN_EPOCHS: int = 100
    NN_BATCH_SIZE: int = 32
    NN_VALIDATION_SPLIT: float = 0.2
    NN_LEARNING_RATE: float = 0.001
    
    GOOD_TRADE_THRESHOLD: float = 0.7
    BAD_TRADE_THRESHOLD: float = 0.3
    VOLUME_SPIKE_THRESHOLD: float = 2.0
    PRICE_CHANGE_THRESHOLD: float = 0.05
    
    DATA_PERIOD: str = '3mo'
    DATA_INTERVAL: str = '1d'
    REALTIME_INTERVAL: str = '1m'
    
    WARNING_ENABLED: bool = True
    WARNING_CHECK_INTERVAL: int = 300
    
    MODEL_PATH: str = os.path.join(os.getcwd(), 'models', 'trading_model.h5')
    DATA_PATH: str = os.path.join(os.getcwd(), 'data')
    LOGS_PATH: str = os.path.join(os.getcwd(), 'logs')
    
    POPULAR_STOCKS = {
        'NASDAQ': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'],
        'NSE': ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'HINDUNILVR', 'ICICIBANK', 'KOTAKBANK', 'BHARTIARTL'],
        'HKEX': ['0700', '0941', '1299', '2318', '0005', '1398', '3988', '0883']
    }


config = TradingConfig()