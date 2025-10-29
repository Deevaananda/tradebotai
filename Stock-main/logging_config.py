import logging
import logging.handlers
import os
from datetime import datetime
from config import config
import colorama
from colorama import Fore, Back, Style
colorama.init()
class ColoredFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Back.YELLOW
    }
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, '')
        record.levelname = f"{log_color}{record.levelname}{Style.RESET_ALL}"
        record.name = f"{Fore.BLUE}{record.name}{Style.RESET_ALL}"
        return super().format(record)
def setup_logging(log_level: str = 'INFO'):
    os.makedirs(config.LOGS_PATH, exist_ok=True)
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {log_level}')
    logger = logging.getLogger()
    logger.setLevel(numeric_level)
    logger.handlers.clear()
    detailed_format = (
        '%(asctime)s - %(name)s - %(levelname)s - '
        '%(filename)s:%(lineno)d - %(funcName)s() - %(message)s'
    )
    simple_format = '%(asctime)s - %(levelname)s - %(name)s - %(message)s'
    console_format = '%(levelname)s - %(name)s - %(message)s'
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = ColoredFormatter(console_format)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    main_log_file = os.path.join(config.LOGS_PATH, 'trading_system.log')
    main_handler = logging.handlers.RotatingFileHandler(
        main_log_file, maxBytes=10*1024*1024, backupCount=5
    )
    main_handler.setLevel(logging.DEBUG)
    main_formatter = logging.Formatter(detailed_format)
    main_handler.setFormatter(main_formatter)
    logger.addHandler(main_handler)
    error_log_file = os.path.join(config.LOGS_PATH, 'errors.log')
    error_handler = logging.handlers.RotatingFileHandler(
        error_log_file, maxBytes=5*1024*1024, backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_formatter = logging.Formatter(detailed_format)
    error_handler.setFormatter(error_formatter)
    logger.addHandler(error_handler)
    trading_log_file = os.path.join(config.LOGS_PATH, 'trading_activity.log')
    trading_handler = logging.handlers.TimedRotatingFileHandler(
        trading_log_file, when='midnight', interval=1, backupCount=30
    )
    trading_handler.setLevel(logging.INFO)
    trading_formatter = logging.Formatter(simple_format)
    trading_handler.setFormatter(trading_formatter)
    trading_logger = logging.getLogger('trading_activity')
    trading_logger.addHandler(trading_handler)
    trading_logger.propagate = False
    data_log_file = os.path.join(config.LOGS_PATH, 'data_fetching.log')
    data_handler = logging.handlers.RotatingFileHandler(
        data_log_file, maxBytes=10*1024*1024, backupCount=3
    )
    data_handler.setLevel(logging.DEBUG)
    data_formatter = logging.Formatter(detailed_format)
    data_handler.setFormatter(data_formatter)
    data_logger = logging.getLogger('data_fetcher')
    data_logger.addHandler(data_handler)
    nn_log_file = os.path.join(config.LOGS_PATH, 'neural_network.log')
    nn_handler = logging.handlers.RotatingFileHandler(
        nn_log_file, maxBytes=10*1024*1024, backupCount=2
    )
    nn_handler.setLevel(logging.DEBUG)
    nn_formatter = logging.Formatter(detailed_format)
    nn_handler.setFormatter(nn_formatter)
    nn_logger = logging.getLogger('neural_network_model')
    nn_logger.addHandler(nn_handler)
    alerts_log_file = os.path.join(config.LOGS_PATH, 'alerts.log')
    alerts_handler = logging.handlers.TimedRotatingFileHandler(
        alerts_log_file, when='midnight', interval=1, backupCount=7
    )
    alerts_handler.setLevel(logging.INFO)
    alerts_formatter = logging.Formatter(simple_format)
    alerts_handler.setFormatter(alerts_formatter)
    alerts_logger = logging.getLogger('warning_system')
    alerts_logger.addHandler(alerts_handler)
    logger.info("="*50)
    logger.info("Trading System Logging Initialized")
    logger.info(f"Log Level: {log_level}")
    logger.info(f"Logs Directory: {config.LOGS_PATH}")
    logger.info(f"Startup Time: {datetime.now().isoformat()}")
    logger.info("="*50)
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
def log_system_info():
    logger = get_logger('system_info')
    logger.info("System Configuration:")
    logger.info(f"Data Path: {config.DATA_PATH}")
    logger.info(f"Model Path: {config.MODEL_PATH}")
    logger.info(f"Logs Path: {config.LOGS_PATH}")
    logger.info(f"Warning System Enabled: {config.WARNING_ENABLED}")
    logger.info(f"Warning Check Interval: {config.WARNING_CHECK_INTERVAL}s")
    for exchange, info in config.EXCHANGES.items():
        logger.info(f"{exchange}: {info}")
    for exchange, stocks in config.POPULAR_STOCKS.items():
        logger.info(f"{exchange} Popular Stocks: {len(stocks)}")
def log_performance_metrics(func_name: str, duration: float, **kwargs):
    perf_logger = get_logger('performance')
    metrics = [f"Function: {func_name}", f"Duration: {duration:.4f}s"]
    for key, value in kwargs.items():
        metrics.append(f"{key}: {value}")
    perf_logger.info(" | ".join(metrics))
def log_trading_decision(symbol: str, exchange: str, recommendation: str, 
                        confidence: float, reasoning: list):
    trading_logger = get_logger('trading_activity')
    decision_info = {
        'symbol': symbol,
        'exchange': exchange,
        'recommendation': recommendation,
        'confidence': f"{confidence:.3f}",
        'reasoning': '; '.join(reasoning)
    }
    log_message = " | ".join([f"{k}: {v}" for k, v in decision_info.items()])
    trading_logger.info(f"TRADE_DECISION | {log_message}")
def log_alert(alert_data: dict):
    alerts_logger = get_logger('warning_system')
    alert_info = {
        'symbol': alert_data.get('symbol', 'N/A'),
        'exchange': alert_data.get('exchange', 'N/A'),
        'type': alert_data.get('alert_type', 'N/A'),
        'level': alert_data.get('level', 'N/A'),
        'price': alert_data.get('current_price', 0),
        'change': f"{alert_data.get('price_change_percent', 0):.2f}%",
        'volume_ratio': f"{alert_data.get('volume_ratio', 0):.1f}x",
        'message': alert_data.get('message', 'N/A')
    }
    log_message = " | ".join([f"{k}: {v}" for k, v in alert_info.items()])
    alerts_logger.info(f"ALERT | {log_message}")
def log_portfolio_update(user_id: str, action: str, **details):
    portfolio_logger = get_logger('portfolio')
    log_details = {
        'user_id': user_id,
        'action': action,
        **details
    }
    log_message = " | ".join([f"{k}: {v}" for k, v in log_details.items()])
    portfolio_logger.info(f"PORTFOLIO | {log_message}")
def log_model_training(training_results: dict):
    nn_logger = get_logger('neural_network_model')
    metrics = [
        f"Accuracy: {training_results.get('test_accuracy', 0):.4f}",
        f"Precision: {training_results.get('test_precision', 0):.4f}",
        f"Recall: {training_results.get('test_recall', 0):.4f}",
        f"Loss: {training_results.get('test_loss', 0):.4f}",
        f"Training Samples: {training_results.get('training_samples', 0)}",
        f"Test Samples: {training_results.get('test_samples', 0)}",
        f"Epochs: {training_results.get('epochs_trained', 0)}"
    ]
    nn_logger.info(f"MODEL_TRAINING | {' | '.join(metrics)}")
def setup_exception_logging():
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            return
        logger = get_logger('exceptions')
        logger.critical("Unhandled exception occurred:", 
                        exc_info=(exc_type, exc_value, exc_traceback))
    import sys
    sys.excepthook = handle_exception
class LogExecutionTime:
    def __init__(self, func_name: str, logger_name: str = 'performance'):
        self.func_name = func_name
        self.logger = get_logger(logger_name)
        self.start_time = None
    def __enter__(self):
        import time
        self.start_time = time.time()
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        duration = time.time() - self.start_time
        if exc_type is not None:
            self.logger.error(f"{self.func_name} failed after {duration:.4f}s: {exc_val}")
        else:
            self.logger.debug(f"{self.func_name} completed in {duration:.4f}s")
def log_execution_time(logger_name: str = 'performance'):
    def decorator(func):
        import functools
        import time
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_logger(logger_name)
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                logger.debug(f"{func.__name__} completed in {duration:.4f}s")
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"{func.__name__} failed after {duration:.4f}s: {str(e)}")
                raise
        return wrapper
    return decorator