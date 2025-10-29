import os
import sys
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import time
from dataclasses import asdict
import logging
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from logging_config import setup_logging, get_logger
from data_fetcher import DataFetcher
from portfolio_manager import PortfolioManager
from technical_analysis import TechnicalAnalyzer
from fast_neural_network import TradingNeuralNetwork
from trade_classifier import TradeClassifier
from warning_system import WarningSystem
from config import config
app = Flask(__name__)
app.config['SECRET_KEY'] = 'trading_system_secret_key_2024'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
setup_logging('INFO')
logger = get_logger(__name__)
trading_system = None
class TradingSystemWeb:
    def __init__(self):
        self.logger = get_logger(__name__)
        self.logger.info("Initializing Trading System Web Interface...")
        try:
            self.data_fetcher = DataFetcher()
            self.portfolio_manager = PortfolioManager(self.data_fetcher)
            self.technical_analyzer = TechnicalAnalyzer()
            self.neural_network = TradingNeuralNetwork()
            self.trade_classifier = TradeClassifier()
            self.warning_system = WarningSystem(self.data_fetcher)
            self.warning_system.add_alert_callback(self._alert_callback)
            self.logger.info("Trading System Web Interface initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize trading system: {str(e)}")
            raise
    def _alert_callback(self, alert):
        try:
            alert_data = asdict(alert)
            alert_data['level'] = alert.level.value
            socketio.emit('new_alert', alert_data)
            self.logger.info(f"Alert emitted: {alert.symbol} - {alert.message}")
        except Exception as e:
            self.logger.error(f"Error in alert callback: {str(e)}")
try:
    trading_system = TradingSystemWeb()
    logger.info("Trading system initialized for web interface")
except Exception as e:
    logger.error(f"Failed to initialize trading system: {str(e)}")
    trading_system = None
@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'running',
        'message': 'Trading System API is operational',
        'version': '1.0.0',
        'endpoints': {
            'portfolio': '/api/portfolio/<user_id>',
            'analysis': '/api/analyze/<symbol>/<exchange>',
            'opportunities': '/api/opportunities',
            'market_data': '/api/market-movers/<exchange>',
            'alerts': '/api/alerts/recent',
            'system_status': '/api/system/status'
        }
    })
@app.route('/api/portfolio/<user_id>')
def api_get_portfolio(user_id):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        summary = trading_system.portfolio_manager.get_portfolio_summary(user_id)
        if summary:
            return jsonify(summary)
        else:
            return jsonify({'error': 'Portfolio not found'}), 404
    except Exception as e:
        logger.error(f"Error getting portfolio for {user_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/portfolio/<user_id>/add', methods=['POST'])
def api_add_position(user_id):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        data = request.json
        symbol = data.get('symbol', '').upper()
        exchange = data.get('exchange', '').upper()
        quantity = int(data.get('quantity', 0))
        avg_cost = float(data.get('avg_cost', 0))
        success = trading_system.portfolio_manager.add_position(
            user_id, symbol, exchange, quantity, avg_cost
        )
        if success:
            return jsonify({'success': True, 'message': f'Added {quantity} shares of {symbol}'})
        else:
            return jsonify({'error': 'Failed to add position'}), 400
    except Exception as e:
        logger.error(f"Error adding position: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/portfolio/<user_id>/remove', methods=['POST'])
def api_remove_position(user_id):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        data = request.json
        symbol = data.get('symbol', '').upper()
        exchange = data.get('exchange', '').upper()
        quantity = data.get('quantity')
        success = trading_system.portfolio_manager.remove_position(
            user_id, symbol, exchange, quantity
        )
        if success:
            return jsonify({'success': True, 'message': 'Position removed successfully'})
        else:
            return jsonify({'error': 'Failed to remove position'}), 400
    except Exception as e:
        logger.error(f"Error removing position: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/analyze/<symbol>/<exchange>')
def api_analyze_stock(symbol, exchange):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        symbol = symbol.upper()
        exchange = exchange.upper()
        recommendation = trading_system.trade_classifier.classify_single_stock(symbol, exchange)
        return jsonify(asdict(recommendation))
    except Exception as e:
        logger.error(f"Error analyzing {symbol} on {exchange}: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/portfolio/<user_id>/analyze')
def api_analyze_portfolio(user_id):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        recommendations = trading_system.trade_classifier.classify_portfolio(user_id)
        results = []
        for rec in recommendations:
            rec_dict = asdict(rec)
            results.append(rec_dict)
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error analyzing portfolio for {user_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/opportunities')
def api_get_opportunities():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        min_confidence = float(request.args.get('min_confidence', 0.7))
        exchanges = request.args.getlist('exchanges') or None
        opportunities = trading_system.trade_classifier.get_market_opportunities(
            exchanges=exchanges, min_confidence=min_confidence
        )
        results = []
        for opp in opportunities:
            opp_dict = asdict(opp)
            results.append(opp_dict)
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting opportunities: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/market-movers/<exchange>')
def api_market_movers(exchange):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        limit = int(request.args.get('limit', 10))
        movers = trading_system.data_fetcher.get_market_movers(exchange.upper(), limit=limit)
        return jsonify(movers)
    except Exception as e:
        logger.error(f"Error getting market movers for {exchange}: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/high-volume/<exchange>')
def api_high_volume(exchange):
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        limit = int(request.args.get('limit', 10))
        high_vol = trading_system.data_fetcher.get_high_volume_stocks(exchange.upper(), limit=limit)
        return jsonify(high_vol)
    except Exception as e:
        logger.error(f"Error getting high volume stocks for {exchange}: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/alerts/toggle', methods=['POST'])
def api_toggle_alerts():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        if trading_system.warning_system.is_enabled:
            trading_system.warning_system.disable()
            return jsonify({'enabled': False, 'message': 'Alerts disabled'})
        else:
            trading_system.warning_system.enable()
            return jsonify({'enabled': True, 'message': 'Alerts enabled'})
    except Exception as e:
        logger.error(f"Error toggling alerts: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/monitoring/toggle', methods=['POST'])
def api_toggle_monitoring():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        if trading_system.warning_system.is_running:
            trading_system.warning_system.stop_monitoring()
            return jsonify({'monitoring': False, 'message': 'Monitoring stopped'})
        else:
            trading_system.warning_system.start_monitoring()
            return jsonify({'monitoring': True, 'message': 'Monitoring started'})
    except Exception as e:
        logger.error(f"Error toggling monitoring: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/alerts/recent')
def api_recent_alerts():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        hours = int(request.args.get('hours', 24))
        alerts = trading_system.warning_system.get_recent_alerts(hours)
        results = []
        for alert in alerts:
            alert_dict = asdict(alert)
            alert_dict['level'] = alert.level.value
            results.append(alert_dict)
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting recent alerts: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/neural-network/train', methods=['POST'])
def api_train_model():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        def train_background():
            try:
                results = trading_system.neural_network.train_model(
                    trading_system.data_fetcher,
                    trading_system.technical_analyzer
                )
                socketio.emit('training_complete', results)
            except Exception as e:
                logger.error(f"Model training error: {str(e)}")
                socketio.emit('training_error', {'error': str(e)})
        thread = threading.Thread(target=train_background)
        thread.daemon = True
        thread.start()
        return jsonify({'message': 'Training started in background'})
    except Exception as e:
        logger.error(f"Error starting model training: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/system/status')
def api_system_status():
    try:
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'})
        nn_info = trading_system.neural_network.get_model_info()
        warning_status = trading_system.warning_system.get_system_status()
        portfolio_count = len(trading_system.portfolio_manager.portfolios)
        exchange_status = {}
        for exchange in config.EXCHANGES.keys():
            try:
                is_open = trading_system.data_fetcher.is_market_open(exchange)
                exchange_status[exchange] = 'Open' if is_open else 'Closed'
            except:
                exchange_status[exchange] = 'Unknown'
        return jsonify({
            'neural_network': nn_info,
            'warning_system': warning_status,
            'portfolio_count': portfolio_count,
            'exchanges': exchange_status,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting system status: {str(e)}")
        return jsonify({'error': str(e)}), 500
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

@app.route('/debug')
def debug():
    with open('debug.html', 'r') as f:
        return f.read()
@socketio.on('connect')
def handle_connect():
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'message': 'Connected to Trading System'})
@socketio.on('disconnect')
def handle_disconnect():
    logger.info(f"Client disconnected: {request.sid}")
@socketio.on('request_status')
def handle_status_request():
    try:
        if trading_system:
            status = api_system_status()
            emit('status_update', status.json)
    except Exception as e:
        logger.error(f"Error handling status request: {str(e)}")
        emit('error', {'message': str(e)})
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'API endpoint not found'}), 404
@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500
if __name__ == '__main__':
    try:
        logger.info("Starting Trading System Web Interface...")
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        socketio.run(app, 
                    host='127.0.0.1', 
                    port=5000, 
                    debug=False,
                    use_reloader=False)
    except Exception as e:
        logger.error(f"Failed to start web interface: {str(e)}")
        print(f"❌ Failed to start web interface: {str(e)}")
        sys.exit(1)