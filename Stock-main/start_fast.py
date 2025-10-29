import os
import sys
import logging
from datetime import datetime
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['MPLBACKEND'] = 'Agg'
os.environ['FLASK_ENV'] = 'production'
os.environ['FLASK_DEBUG'] = '0'
import warnings
warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.ERROR)
print("Starting Trading Helper (Ultra-Fast Mode)")
print("=" * 50)
try:
    from flask import Flask, render_template, jsonify, request
    from flask_cors import CORS
    from flask_socketio import SocketIO
    from fast_portfolio_manager import FastPortfolioManager
    print("Initializing ultra-fast system...")
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'trading_system_fast'
    CORS(app)
    socketio = SocketIO(app, cors_allowed_origins="*", logger=False, engineio_logger=False)
    fast_portfolio = FastPortfolioManager()
    if not fast_portfolio.get_all_portfolios():
        fast_portfolio.create_sample_portfolio("demo")
        print("Created demo portfolio with sample data")
    print("Fast portfolio manager initialized")
    @app.route('/')
    def dashboard():
        return render_template('dashboard.html')
    @app.route('/portfolio')
    def portfolio():
        return render_template('portfolio.html')
    @app.route('/alerts')
    def alerts():
        return render_template('alerts.html')
    @app.route('/analysis')
    def analysis():
        return render_template('analysis.html')
    @app.route('/scanner')
    def scanner():
        return render_template('scanner.html')
    @app.route('/system')
    def system_status():
        return render_template('system_status.html')
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from logging_config import setup_logging, get_logger
    from data_fetcher import DataFetcher
    from portfolio_manager import PortfolioManager
    from technical_analysis import TechnicalAnalyzer
    from fast_neural_network import TradingNeuralNetwork
    from trade_classifier import TradeClassifier
    from warning_system import WarningSystem
    from config import config
    setup_logging('WARNING')
    print("Initializing real trading system...")
    data_fetcher = DataFetcher()
    portfolio_manager = PortfolioManager(data_fetcher)
    technical_analyzer = TechnicalAnalyzer()
    neural_network = TradingNeuralNetwork()
    trade_classifier = TradeClassifier()
    warning_system = WarningSystem(data_fetcher)
    print("Real trading system initialized")
    @app.route('/api/system/status')
    def api_system_status():
        stats = fast_portfolio.get_portfolio_stats()
        nn_info = neural_network.get_model_info()
        warning_status = warning_system.get_system_status()
        exchange_status = {}
        for exchange in config.EXCHANGES.keys():
            try:
                is_open = data_fetcher.is_market_open(exchange)
                exchange_status[exchange] = 'Open' if is_open else 'Closed'
            except:
                exchange_status[exchange] = 'Unknown'
        return jsonify({
            'neural_network': nn_info,
            'warning_system': warning_status,
            'portfolio_count': stats['total_portfolios'],
            'exchanges': exchange_status,
            'timestamp': datetime.now().isoformat()
        })
    @app.route('/api/portfolio/<user_id>')
    def api_get_portfolio(user_id):
        portfolio = fast_portfolio.get_portfolio_summary(user_id)
        if portfolio:
            return jsonify(portfolio)
        else:
            return jsonify({'error': 'Portfolio not found'}), 404
    @app.route('/api/portfolio/<user_id>/add', methods=['POST'])
    def api_add_position(user_id):
        try:
            data = request.json
            symbol = data.get('symbol', '').upper()
            exchange = data.get('exchange', '').upper()
            quantity = int(data.get('quantity', 0))
            avg_cost = float(data.get('avg_cost', 0))
            success = fast_portfolio.add_position(user_id, symbol, exchange, quantity, avg_cost)
            if success:
                return jsonify({'success': True, 'message': f'Added {quantity} shares of {symbol}'})
            else:
                return jsonify({'error': 'Failed to add position'}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    @app.route('/api/portfolio/<user_id>/remove', methods=['POST'])
    def api_remove_position(user_id):
        try:
            data = request.json
            symbol = data.get('symbol', '').upper()
            exchange = data.get('exchange', '').upper()
            quantity = data.get('quantity')
            success = fast_portfolio.remove_position(user_id, symbol, exchange, quantity)
            if success:
                return jsonify({'success': True, 'message': 'Position removed successfully'})
            else:
                return jsonify({'error': 'Failed to remove position'}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    @app.route('/api/alerts/recent')
    def api_recent_alerts():
        mock_alerts = [
            {
                'symbol': 'AAPL',
                'exchange': 'NASDAQ',
                'level': 'INFO',
                'message': 'Price increased by 2.3%',
                'timestamp': datetime.now().isoformat()
            },
            {
                'symbol': 'TSLA',
                'exchange': 'NASDAQ', 
                'level': 'WARNING',
                'message': 'High volume activity detected',
                'timestamp': datetime.now().isoformat()
            }
        ]
        return jsonify(mock_alerts)
    @app.route('/api/opportunities')
    def api_get_opportunities():
        mock_opportunities = [
            {
                'symbol': 'NVDA',
                'exchange': 'NASDAQ',
                'recommendation': 'BUY',
                'confidence': 0.85,
                'reasoning': 'Strong technical indicators'
            },
            {
                'symbol': 'META',
                'exchange': 'NASDAQ',
                'recommendation': 'HOLD',
                'confidence': 0.72,
                'reasoning': 'Neutral market sentiment'
            }
        ]
        return jsonify(mock_opportunities)
    @app.route('/api/analyze/<symbol>/<exchange>')
    def api_analyze_stock(symbol, exchange):
        try:
            recommendation = trade_classifier.classify_single_stock(symbol.upper(), exchange.upper())
            return jsonify({
                'symbol': recommendation.symbol,
                'exchange': recommendation.exchange,
                'recommendation': recommendation.recommendation,
                'confidence': recommendation.confidence,
                'reasoning': recommendation.reasoning,
                'timestamp': recommendation.timestamp
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    @app.route('/api/neural-network/train', methods=['POST'])
    def api_train_model():
        try:
            import threading
            def train_background():
                try:
                    results = neural_network.train_model(data_fetcher, technical_analyzer, max_stocks=15)
                    print(f"Training completed! Accuracy: {results.get('test_accuracy', 0):.4f}")
                except Exception as e:
                    print(f"Training error: {str(e)}")
            thread = threading.Thread(target=train_background)
            thread.daemon = True
            thread.start()
            return jsonify({'message': 'Training started in background'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    @socketio.on('connect')
    def handle_connect():
        print("Client connected")
    @socketio.on('disconnect')
    def handle_disconnect():
        print("Client disconnected")
    print("System initialized successfully")
    print("\nStarting Web Interface...")
    print("Access Trading Helper at: http://127.0.0.1:5000")
    print("REAL Neural Network Available!")
    print("Features: Real stock data, trained AI model, technical analysis")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    socketio.run(
        app, 
        host='127.0.0.1', 
        port=5000, 
        debug=False,
        use_reloader=False,
        log_output=False
    )
except KeyboardInterrupt:
    print("\n\nTrading Helper stopped by user")
except Exception as e:
    print(f"\nError starting Trading Helper: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)