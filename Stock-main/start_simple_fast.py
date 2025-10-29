import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
print("Starting Trading Helper (Ultra-Fast Mode)")
print("=" * 50)
print("Initializing ultra-fast system...")
try:
    from fast_portfolio_manager import FastPortfolioManager
    portfolio_manager = FastPortfolioManager()
    print("Fast portfolio manager initialized")
    print("Ultra-fast system initialized successfully")
    print("")
    print("Starting Web Interface (Ultra-Fast Mode)...")
    print("Access Trading Helper at: http://127.0.0.1:5000")
    print("Portfolio loading: INSTANT")
    print("Using mock data for demonstration")
    print("All features work without delays!")
    print("")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    from web_app import app, socketio
    socketio.run(app, 
                host='127.0.0.1', 
                port=5000, 
                debug=False,
                use_reloader=False)
except KeyboardInterrupt:
    print("")
    print("")
    print("Trading Helper stopped by user")
except Exception as e:
    print(f"Error starting Trading Helper: {e}")
    sys.exit(1)