import os
import sys
import argparse
import json
from typing import Dict, List, Optional
from datetime import datetime
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from logging_config import setup_logging, log_system_info, setup_exception_logging, get_logger
setup_logging('INFO')
setup_exception_logging()
log_system_info()
from data_fetcher import DataFetcher
from portfolio_manager import PortfolioManager
from technical_analysis import TechnicalAnalyzer
from fast_neural_network import TradingNeuralNetwork
from trade_classifier import TradeClassifier
from warning_system import WarningSystem
from config import config
class TradingSystemApp:
    def __init__(self):
        self.logger = get_logger(__name__)
        self.logger.info("Initializing Trading System...")
        try:
            self.data_fetcher = DataFetcher()
            self.portfolio_manager = PortfolioManager(self.data_fetcher)
            self.technical_analyzer = TechnicalAnalyzer()
            self.neural_network = TradingNeuralNetwork()
            self.trade_classifier = TradeClassifier()
            self.warning_system = WarningSystem(self.data_fetcher)
            self.warning_system.add_alert_callback(self._alert_callback)
            self.logger.info("Trading System initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize trading system: {str(e)}")
            raise
    def _alert_callback(self, alert):
        from logging_config import log_alert
        from dataclasses import asdict
        log_alert(asdict(alert))
        print(f"\n🚨 ALERT: {alert.symbol} ({alert.exchange})")
        print(f"   Level: {alert.level.value}")
        print(f"   Message: {alert.message}")
        print(f"   Price: ${alert.current_price:.2f} ({alert.price_change_percent:+.2f}%)")
        if alert.volume_ratio > 1:
            print(f"   Volume: {alert.volume_ratio:.1f}x average")
        print()
    def show_menu(self):
        print("\n" + "="*60)
        print("          REAL-TIME TRADING SYSTEM")
        print("="*60)
        print("1.  Portfolio Management")
        print("2.  Trade Analysis & Recommendations")
        print("3.  Market Scanner")
        print("4.  Warning System Control")
        print("5.  Neural Network Management")
        print("6.  System Status")
        print("7.  Settings")
        print("8.  Help")
        print("0.  Exit")
        print("="*60)
    def portfolio_menu(self):
        while True:
            print("\n" + "="*50)
            print("         PORTFOLIO MANAGEMENT")
            print("="*50)
            print("1. View Portfolio")
            print("2. Add Position")
            print("3. Remove Position")
            print("4. Import Portfolio (CSV)")
            print("5. Export Portfolio (CSV)")
            print("6. Portfolio Analysis")
            print("0. Back to Main Menu")
            print("="*50)
            choice = input("Select option: ").strip()
            if choice == '0':
                break
            elif choice == '1':
                self.view_portfolio()
            elif choice == '2':
                self.add_position()
            elif choice == '3':
                self.remove_position()
            elif choice == '4':
                self.import_portfolio()
            elif choice == '5':
                self.export_portfolio()
            elif choice == '6':
                self.analyze_portfolio()
            else:
                print("Invalid option. Please try again.")
    def view_portfolio(self):
        user_id = input("Enter user ID: ").strip()
        if not user_id:
            print("User ID cannot be empty.")
            return
        try:
            summary = self.portfolio_manager.get_portfolio_summary(user_id)
            if not summary:
                print(f"No portfolio found for user {user_id}")
                return
            print(f"\n📊 Portfolio Summary for {user_id}")
            print("="*50)
            print(f"Total Positions: {summary['total_positions']}")
            print(f"Total Invested: ${summary['total_invested']:,.2f}")
            print(f"Total Market Value: ${summary['total_market_value']:,.2f}")
            print(f"Total P&L: ${summary['total_unrealized_pnl']:,.2f} ({summary['total_unrealized_pnl_percent']:.2f}%)")
            print(f"\n📈 By Exchange:")
            for exchange, data in summary['by_exchange'].items():
                pnl_pct = (data['pnl'] / data['invested'] * 100) if data['invested'] > 0 else 0
                print(f"  {exchange}: ${data['market_value']:,.2f} ({pnl_pct:+.2f}%)")
            if summary['top_gainers']:
                print(f"\n🚀 Top Gainers:")
                for gainer in summary['top_gainers'][:3]:
                    print(f"  {gainer['symbol']} ({gainer['exchange']}): {gainer['unrealized_pnl_percent']:+.2f}%")
            if summary['top_losers']:
                print(f"\n📉 Top Losers:")
                for loser in summary['top_losers'][:3]:
                    print(f"  {loser['symbol']} ({loser['exchange']}): {loser['unrealized_pnl_percent']:+.2f}%")
        except Exception as e:
            print(f"Error viewing portfolio: {str(e)}")
            self.logger.error(f"Error viewing portfolio for {user_id}: {str(e)}")
    def add_position(self):
        try:
            user_id = input("Enter user ID: ").strip()
            symbol = input("Enter stock symbol: ").strip().upper()
            exchange = input("Enter exchange (NASDAQ/NSE/HKEX): ").strip().upper()
            quantity = int(input("Enter quantity: ").strip())
            avg_cost = float(input("Enter average cost per share: ").strip())
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            success = self.portfolio_manager.add_position(user_id, symbol, exchange, quantity, avg_cost)
            if success:
                print(f"✅ Added {quantity} shares of {symbol} ({exchange}) at ${avg_cost:.2f}")
            else:
                print("❌ Failed to add position")
        except ValueError:
            print("❌ Invalid input. Please enter valid numbers for quantity and cost.")
        except Exception as e:
            print(f"❌ Error adding position: {str(e)}")
    def remove_position(self):
        try:
            user_id = input("Enter user ID: ").strip()
            symbol = input("Enter stock symbol: ").strip().upper()
            exchange = input("Enter exchange: ").strip().upper()
            quantity_input = input("Enter quantity to remove (press Enter for all): ").strip()
            quantity = int(quantity_input) if quantity_input else None
            success = self.portfolio_manager.remove_position(user_id, symbol, exchange, quantity)
            if success:
                action = f"all shares" if quantity is None else f"{quantity} shares"
                print(f"✅ Removed {action} of {symbol} ({exchange})")
            else:
                print("❌ Failed to remove position")
        except ValueError:
            print("❌ Invalid input. Please enter a valid number for quantity.")
        except Exception as e:
            print(f"❌ Error removing position: {str(e)}")
    def import_portfolio(self):
        try:
            user_id = input("Enter user ID: ").strip()
            csv_file = input("Enter CSV file path: ").strip()
            if not os.path.exists(csv_file):
                print("❌ File not found")
                return
            success = self.portfolio_manager.import_portfolio_from_csv(user_id, csv_file)
            if success:
                print("✅ Portfolio imported successfully")
            else:
                print("❌ Failed to import portfolio")
        except Exception as e:
            print(f"❌ Error importing portfolio: {str(e)}")
    def export_portfolio(self):
        try:
            user_id = input("Enter user ID: ").strip()
            csv_file = input("Enter output CSV file path: ").strip()
            success = self.portfolio_manager.export_portfolio_to_csv(user_id, csv_file)
            if success:
                print(f"✅ Portfolio exported to {csv_file}")
            else:
                print("❌ Failed to export portfolio")
        except Exception as e:
            print(f"❌ Error exporting portfolio: {str(e)}")
    def analyze_portfolio(self):
        try:
            user_id = input("Enter user ID: ").strip()
            print("🔍 Analyzing portfolio positions...")
            recommendations = self.trade_classifier.classify_portfolio(user_id)
            if not recommendations:
                print("❌ No positions found or analysis failed")
                return
            print(f"\n📊 Portfolio Analysis Results ({len(recommendations)} positions)")
            print("="*80)
            for rec in recommendations:
                status_emoji = {"GOOD": "🚀", "BAD": "⚠️", "HOLD": "⏸️"}
                emoji = status_emoji.get(rec.recommendation, "❓")
                print(f"{emoji} {rec.symbol} ({rec.exchange})")
                print(f"   Recommendation: {rec.recommendation} (Confidence: {rec.confidence:.2f})")
                print(f"   Current Price: ${rec.current_price:.2f}")
                if rec.price_target:
                    print(f"   Price Target: ${rec.price_target:.2f}")
                if rec.stop_loss:
                    print(f"   Stop Loss: ${rec.stop_loss:.2f}")
                if rec.risk_reward_ratio:
                    print(f"   Risk/Reward: {rec.risk_reward_ratio:.2f}")
                print(f"   Reasoning: {rec.reasoning[0] if rec.reasoning else 'N/A'}")
                print()
        except Exception as e:
            print(f"❌ Error analyzing portfolio: {str(e)}")
    def market_scanner_menu(self):
        while True:
            print("\n" + "="*50)
            print("           MARKET SCANNER")
            print("="*50)
            print("1. Find Market Opportunities")
            print("2. Analyze Specific Stock")
            print("3. Sector Analysis")
            print("4. Market Movers")
            print("5. High Volume Stocks")
            print("0. Back to Main Menu")
            print("="*50)
            choice = input("Select option: ").strip()
            if choice == '0':
                break
            elif choice == '1':
                self.find_opportunities()
            elif choice == '2':
                self.analyze_stock()
            elif choice == '3':
                self.sector_analysis()
            elif choice == '4':
                self.show_market_movers()
            elif choice == '5':
                self.show_high_volume_stocks()
            else:
                print("Invalid option. Please try again.")
    def find_opportunities(self):
        try:
            min_confidence = input("Enter minimum confidence (0.1-1.0, default 0.7): ").strip()
            min_confidence = float(min_confidence) if min_confidence else 0.7
            print("🔍 Scanning for opportunities...")
            opportunities = self.trade_classifier.get_market_opportunities(min_confidence=min_confidence)
            if not opportunities:
                print("❌ No high-confidence opportunities found")
                return
            print(f"\n🎯 Found {len(opportunities)} Trading Opportunities")
            print("="*80)
            for opp in opportunities[:10]:
                status_emoji = {"GOOD": "🚀", "BAD": "⚠️"}
                emoji = status_emoji.get(opp.recommendation, "❓")
                print(f"{emoji} {opp.symbol} ({opp.exchange}) - {opp.recommendation}")
                print(f"   Confidence: {opp.confidence:.3f}")
                print(f"   Current Price: ${opp.current_price:.2f}")
                if opp.price_target:
                    potential = ((opp.price_target - opp.current_price) / opp.current_price) * 100
                    print(f"   Target: ${opp.price_target:.2f} ({potential:+.1f}%)")
                print(f"   Key Signal: {opp.reasoning[0] if opp.reasoning else 'N/A'}")
                print()
        except ValueError:
            print("❌ Invalid confidence value")
        except Exception as e:
            print(f"❌ Error finding opportunities: {str(e)}")
    def analyze_stock(self):
        try:
            symbol = input("Enter stock symbol: ").strip().upper()
            exchange = input("Enter exchange (NASDAQ/NSE/HKEX): ").strip().upper()
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            print(f"🔍 Analyzing {symbol} on {exchange}...")
            recommendation = self.trade_classifier.classify_single_stock(symbol, exchange)
            status_emoji = {"GOOD": "🚀", "BAD": "⚠️", "HOLD": "⏸️"}
            emoji = status_emoji.get(recommendation.recommendation, "❓")
            print(f"\n{emoji} Analysis Results for {symbol} ({exchange})")
            print("="*60)
            print(f"Recommendation: {recommendation.recommendation}")
            print(f"Confidence: {recommendation.confidence:.3f}")
            print(f"Current Price: ${recommendation.current_price:.2f}")
            if recommendation.price_target:
                print(f"Price Target: ${recommendation.price_target:.2f}")
            if recommendation.stop_loss:
                print(f"Stop Loss: ${recommendation.stop_loss:.2f}")
            if recommendation.risk_reward_ratio:
                print(f"Risk/Reward Ratio: {recommendation.risk_reward_ratio:.2f}")
            print(f"\nTechnical Signals:")
            for indicator, signal in recommendation.technical_signals.items():
                print(f"  {indicator}: {signal}")
            print(f"\nReasoning:")
            for reason in recommendation.reasoning:
                print(f"  • {reason}")
        except Exception as e:
            print(f"❌ Error analyzing stock: {str(e)}")
    def sector_analysis(self):
        try:
            exchange = input("Enter exchange (NASDAQ/NSE/HKEX): ").strip().upper()
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            print(f"🔍 Analyzing {exchange} market sentiment...")
            analysis = self.trade_classifier.get_sector_analysis(exchange)
            sentiment_emoji = {"BULLISH": "📈", "BEARISH": "📉", "NEUTRAL": "➖"}
            emoji = sentiment_emoji.get(analysis['sentiment'], "❓")
            print(f"\n{emoji} {exchange} Market Analysis")
            print("="*50)
            print(f"Overall Sentiment: {analysis['sentiment']}")
            print(f"Confidence: {analysis['confidence']:.1%}")
            print(f"Total Stocks Analyzed: {analysis['total_stocks']}")
            print(f"Good Trades: {analysis['good_count']} ({analysis['good_percentage']:.1f}%)")
            print(f"Bad Trades: {analysis['bad_count']} ({analysis['bad_percentage']:.1f}%)")
            print(f"Hold Positions: {analysis['hold_count']} ({analysis['hold_percentage']:.1f}%)")
            print(f"\nAnalysis: {analysis['analysis']}")
        except Exception as e:
            print(f"❌ Error in sector analysis: {str(e)}")
    def show_market_movers(self):
        try:
            exchange = input("Enter exchange (NASDAQ/NSE/HKEX): ").strip().upper()
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            print(f"🔍 Fetching market movers for {exchange}...")
            movers = self.data_fetcher.get_market_movers(exchange, limit=15)
            if not movers:
                print("❌ No market movers found")
                return
            print(f"\n📊 {exchange} Market Movers")
            print("="*60)
            print(f"{'Symbol':<10} {'Price':<10} {'Change':<10} {'Volume':<12}")
            print("-" * 60)
            for mover in movers:
                direction = "🔼" if mover['change_percent'] > 0 else "🔽"
                print(f"{mover['symbol']:<10} ${mover['current_price']:<9.2f} "
                      f"{direction}{mover['change_percent']:>6.2f}% {mover['volume']:<12,}")
        except Exception as e:
            print(f"❌ Error fetching market movers: {str(e)}")
    def show_high_volume_stocks(self):
        try:
            exchange = input("Enter exchange (NASDAQ/NSE/HKEX): ").strip().upper()
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            print(f"🔍 Fetching high volume stocks for {exchange}...")
            high_vol_stocks = self.data_fetcher.get_high_volume_stocks(exchange, limit=15)
            if not high_vol_stocks:
                print("❌ No high volume stocks found")
                return
            print(f"\n📊 {exchange} High Volume Stocks")
            print("="*70)
            print(f"{'Symbol':<10} {'Price':<10} {'Change':<10} {'Vol Ratio':<10} {'Volume':<12}")
            print("-" * 70)
            for stock in high_vol_stocks:
                direction = "🔼" if stock['change_percent'] > 0 else "🔽"
                print(f"{stock['symbol']:<10} ${stock['current_price']:<9.2f} "
                      f"{direction}{stock['change_percent']:>6.2f}% {stock['volume_ratio']:<9.1f}x "
                      f"{stock['volume']:<12,}")
        except Exception as e:
            print(f"❌ Error fetching high volume stocks: {str(e)}")
    def warning_system_menu(self):
        while True:
            status = "🟢 ENABLED" if self.warning_system.is_enabled else "🔴 DISABLED"
            monitoring = "🔄 RUNNING" if self.warning_system.is_running else "⏸️ STOPPED"
            print(f"\n" + "="*50)
            print(f"        WARNING SYSTEM CONTROL")
            print("="*50)
            print(f"Status: {status} | Monitoring: {monitoring}")
            print("="*50)
            print("1. Enable/Disable System")
            print("2. Start/Stop Monitoring")
            print("3. View Recent Alerts")
            print("4. Alert Summary")
            print("5. Configure Thresholds")
            print("6. Manual Scan")
            print("7. Manage Watchlist")
            print("0. Back to Main Menu")
            print("="*50)
            choice = input("Select option: ").strip()
            if choice == '0':
                break
            elif choice == '1':
                self.toggle_warning_system()
            elif choice == '2':
                self.toggle_monitoring()
            elif choice == '3':
                self.view_recent_alerts()
            elif choice == '4':
                self.alert_summary()
            elif choice == '5':
                self.configure_thresholds()
            elif choice == '6':
                self.manual_scan()
            elif choice == '7':
                self.manage_watchlist()
            else:
                print("Invalid option. Please try again.")
    def toggle_warning_system(self):
        if self.warning_system.is_enabled:
            self.warning_system.disable()
            print("⏸️ Warning system disabled")
        else:
            self.warning_system.enable()
            print("🟢 Warning system enabled")
    def toggle_monitoring(self):
        if self.warning_system.is_running:
            self.warning_system.stop_monitoring()
            print("⏹️ Monitoring stopped")
        else:
            self.warning_system.start_monitoring()
            print("▶️ Monitoring started")
    def view_recent_alerts(self):
        try:
            hours = input("Show alerts from last N hours (default 24): ").strip()
            hours = int(hours) if hours else 24
            alerts = self.warning_system.get_recent_alerts(hours)
            if not alerts:
                print(f"📭 No alerts in the last {hours} hours")
                return
            print(f"\n🚨 Recent Alerts ({hours} hours) - {len(alerts)} total")
            print("="*80)
            for alert in alerts[-20:]:
                level_emoji = {
                    "LOW": "🟡", "MEDIUM": "🟠", "HIGH": "🔴", "CRITICAL": "🚨"
                }
                emoji = level_emoji.get(alert.level.value, "❓")
                timestamp = datetime.fromisoformat(alert.timestamp.replace('Z', '+00:00'))
                time_str = timestamp.strftime("%H:%M:%S")
                print(f"{emoji} {time_str} - {alert.symbol} ({alert.exchange})")
                print(f"   {alert.message}")
                if alert.volume_ratio > 1:
                    print(f"   Price: ${alert.current_price:.2f} | Volume: {alert.volume_ratio:.1f}x")
                print()
        except ValueError:
            print("❌ Invalid number of hours")
        except Exception as e:
            print(f"❌ Error viewing alerts: {str(e)}")
    def alert_summary(self):
        try:
            summary = self.warning_system.get_alert_summary()
            print(f"\n📊 Alert Summary (Last 24 Hours)")
            print("="*50)
            print(f"Total Alerts: {summary['total_alerts']}")
            if summary['by_level']:
                print(f"\nBy Level:")
                for level, count in summary['by_level'].items():
                    print(f"  {level}: {count}")
            if summary['by_exchange']:
                print(f"\nBy Exchange:")
                for exchange, count in summary['by_exchange'].items():
                    print(f"  {exchange}: {count}")
            if summary['most_active_stocks']:
                print(f"\nMost Active Stocks:")
                for stock, count in summary['most_active_stocks'][:5]:
                    print(f"  {stock}: {count} alerts")
        except Exception as e:
            print(f"❌ Error getting alert summary: {str(e)}")
    def configure_thresholds(self):
        try:
            current = self.warning_system.get_alert_thresholds()
            print(f"\n⚙️ Current Alert Thresholds:")
            print("="*40)
            for key, value in current.items():
                if 'price_change' in key:
                    print(f"{key}: {value*100:.1f}%")
                else:
                    print(f"{key}: {value:.1f}x")
            print(f"\nPress Enter to keep current value")
            new_thresholds = {}
            for key, current_value in current.items():
                if 'price_change' in key:
                    prompt = f"{key} ({current_value*100:.1f}%): "
                    new_value = input(prompt).strip()
                    if new_value:
                        new_thresholds[key] = float(new_value) / 100
                else:
                    prompt = f"{key} ({current_value:.1f}x): "
                    new_value = input(prompt).strip()
                    if new_value:
                        new_thresholds[key] = float(new_value)
            if new_thresholds:
                self.warning_system.set_alert_thresholds(new_thresholds)
                print("✅ Thresholds updated")
            else:
                print("ℹ️ No changes made")
        except ValueError:
            print("❌ Invalid threshold value")
        except Exception as e:
            print(f"❌ Error configuring thresholds: {str(e)}")
    def manual_scan(self):
        try:
            exchange = input("Enter exchange to scan (or Enter for all): ").strip().upper()
            exchange = exchange if exchange in config.EXCHANGES else None
            print("🔍 Scanning for alerts...")
            alerts = self.warning_system.manual_scan(exchange)
            print(f"✅ Scan complete. Found {len(alerts)} recent alerts.")
        except Exception as e:
            print(f"❌ Error in manual scan: {str(e)}")
    def manage_watchlist(self):
        try:
            watchlist = self.warning_system.get_watchlist()
            print(f"\n📋 Current Watchlist:")
            for exchange, symbols in watchlist.items():
                print(f"{exchange}: {len(symbols)} symbols")
            print(f"\n1. Add symbols to watchlist")
            print(f"2. Remove symbols from watchlist")
            print(f"3. View watchlist details")
            print(f"0. Back")
            choice = input("Select option: ").strip()
            if choice == '1':
                exchange = input("Enter exchange: ").strip().upper()
                symbols_input = input("Enter symbols (comma-separated): ").strip()
                symbols = [s.strip().upper() for s in symbols_input.split(',') if s.strip()]
                if symbols:
                    self.warning_system.add_to_watchlist(exchange, symbols)
                    print(f"✅ Added {len(symbols)} symbols to {exchange} watchlist")
            elif choice == '2':
                exchange = input("Enter exchange: ").strip().upper()
                symbols_input = input("Enter symbols to remove (comma-separated): ").strip()
                symbols = [s.strip().upper() for s in symbols_input.split(',') if s.strip()]
                if symbols:
                    self.warning_system.remove_from_watchlist(exchange, symbols)
                    print(f"✅ Removed {len(symbols)} symbols from {exchange} watchlist")
            elif choice == '3':
                for exchange, symbols in watchlist.items():
                    print(f"\n{exchange} ({len(symbols)} symbols):")
                    for i, symbol in enumerate(symbols, 1):
                        print(f"  {i:2d}. {symbol}")
        except Exception as e:
            print(f"❌ Error managing watchlist: {str(e)}")
    def neural_network_menu(self):
        while True:
            model_info = self.neural_network.get_model_info()
            status = "🟢 TRAINED" if model_info['is_trained'] else "🔴 NOT TRAINED"
            print(f"\n" + "="*50)
            print(f"      NEURAL NETWORK MANAGEMENT")
            print("="*50)
            print(f"Status: {status}")
            if model_info['is_trained']:
                print(f"Classes: {', '.join(model_info['classes'])}")
            print("="*50)
            print("1. Train Model")
            print("2. Retrain with New Data")
            print("3. Model Information")
            print("4. Test Prediction")
            print("0. Back to Main Menu")
            print("="*50)
            choice = input("Select option: ").strip()
            if choice == '0':
                break
            elif choice == '1':
                self.train_model()
            elif choice == '2':
                self.retrain_model()
            elif choice == '3':
                self.show_model_info()
            elif choice == '4':
                self.test_prediction()
            else:
                print("Invalid option. Please try again.")
    def train_model(self):
        try:
            print("🤖 Starting neural network training...")
            print("This may take several minutes...")
            results = self.neural_network.train_model(
                self.data_fetcher, 
                self.technical_analyzer
            )
            print(f"\n✅ Model training completed!")
            print(f"Test Accuracy: {results['test_accuracy']:.4f}")
            print(f"Test Precision: {results['test_precision']:.4f}")
            print(f"Test Recall: {results['test_recall']:.4f}")
            print(f"Training Samples: {results['training_samples']}")
            print(f"Test Samples: {results['test_samples']}")
        except Exception as e:
            print(f"❌ Error training model: {str(e)}")
            self.logger.error(f"Model training error: {str(e)}")
    def retrain_model(self):
        try:
            confirm = input("This will retrain the model with fresh data. Continue? (y/N): ")
            if confirm.lower() != 'y':
                return
            print("🤖 Retraining model with new data...")
            self.neural_network.retrain_with_new_data(
                self.data_fetcher, 
                self.technical_analyzer
            )
            print("✅ Model retraining completed!")
        except Exception as e:
            print(f"❌ Error retraining model: {str(e)}")
    def show_model_info(self):
        try:
            info = self.neural_network.get_model_info()
            print(f"\n🤖 Neural Network Model Information")
            print("="*50)
            print(f"Trained: {'Yes' if info['is_trained'] else 'No'}")
            print(f"Model Path: {info['model_path']}")
            if info['is_trained']:
                print(f"Classes: {', '.join(info['classes'])}")
                if 'total_params' in info:
                    print(f"Total Parameters: {info['total_params']:,}")
                if 'layers' in info:
                    print(f"Number of Layers: {info['layers']}")
        except Exception as e:
            print(f"❌ Error getting model info: {str(e)}")
    def test_prediction(self):
        try:
            if not self.neural_network.is_trained:
                print("❌ Model is not trained yet. Please train the model first.")
                return
            symbol = input("Enter stock symbol: ").strip().upper()
            exchange = input("Enter exchange: ").strip().upper()
            if exchange not in config.EXCHANGES:
                print(f"Invalid exchange. Supported: {', '.join(config.EXCHANGES.keys())}")
                return
            print(f"🔍 Getting prediction for {symbol} ({exchange})...")
            data = self.data_fetcher.get_stock_data(symbol, exchange, period='3mo')
            if data is None or len(data) < 50:
                print("❌ Insufficient data for prediction")
                return
            features = self.technical_analyzer.get_feature_vector(data)
            prediction = self.neural_network.predict(features)
            print(f"\n🤖 AI Prediction for {symbol}")
            print("="*40)
            print(f"Prediction: {prediction['prediction']}")
            print(f"Confidence: {prediction['confidence']:.3f}")
            print(f"\nProbabilities:")
            for class_name, prob in prediction['probabilities'].items():
                print(f"  {class_name}: {prob:.3f}")
        except Exception as e:
            print(f"❌ Error testing prediction: {str(e)}")
    def show_system_status(self):
        try:
            print(f"\n🖥️ Trading System Status")
            print("="*60)
            nn_info = self.neural_network.get_model_info()
            nn_status = "🟢 Ready" if nn_info['is_trained'] else "🔴 Not Trained"
            print(f"Neural Network: {nn_status}")
            warning_status = self.warning_system.get_system_status()
            warning_enabled = "🟢 Enabled" if warning_status['is_enabled'] else "🔴 Disabled"
            warning_monitoring = "🔄 Running" if warning_status['is_monitoring'] else "⏸️ Stopped"
            print(f"Warning System: {warning_enabled} | Monitoring: {warning_monitoring}")
            portfolio_count = len(self.portfolio_manager.portfolios)
            print(f"Portfolios Loaded: {portfolio_count}")
            print(f"\nSupported Exchanges:")
            for exchange, info in config.EXCHANGES.items():
                market_open = self.data_fetcher.is_market_open(exchange)
                status = "🟢 Open" if market_open else "🔴 Closed"
                print(f"  {exchange}: {status}")
            if warning_status['is_enabled']:
                print(f"\nWarning System Details:")
                print(f"  Watched Symbols: {warning_status['total_watched_symbols']}")
                print(f"  Recent Alerts: {warning_status['recent_alert_count']}")
                print(f"  Check Interval: {warning_status['check_interval']}s")
            print(f"\nSystem Configuration:")
            print(f"  Data Path: {config.DATA_PATH}")
            print(f"  Model Path: {config.MODEL_PATH}")
            print(f"  Logs Path: {config.LOGS_PATH}")
        except Exception as e:
            print(f"❌ Error getting system status: {str(e)}")
    def settings_menu(self):
        print(f"\n⚙️ Settings")
        print("="*40)
        print("Current configuration is loaded from config.py")
        print("To modify settings, edit the config.py file and restart the application.")
        print("\nKey Settings:")
        print(f"  Warning System Enabled: {config.WARNING_ENABLED}")
        print(f"  Warning Check Interval: {config.WARNING_CHECK_INTERVAL}s")
        print(f"  Neural Network Epochs: {config.NN_EPOCHS}")
        print(f"  Data Period: {config.DATA_PERIOD}")
        print(f"  RSI Period: {config.RSI_PERIOD}")
        input("\nPress Enter to continue...")
    def show_help(self):
        print(f"\n📖 Help - Real-Time Trading System")
        print("="*60)
        print("This system provides:")
        print("• Portfolio management across NASDAQ, NSE, and HKEX")
        print("• AI-powered trade recommendations using neural networks")
        print("• Real-time market monitoring and alerts")
        print("• Technical analysis with multiple indicators")
        print("• Market scanning for opportunities")
        print("\nQuick Start:")
        print("1. Add stocks to your portfolio (Menu 1)")
        print("2. Train the AI model if not done (Menu 5 -> Option 1)")
        print("3. Enable warning system (Menu 4 -> Option 1)")
        print("4. Start monitoring (Menu 4 -> Option 2)")
        print("5. Analyze your portfolio (Menu 1 -> Option 6)")
        print("6. Find market opportunities (Menu 3 -> Option 1)")
        print("\nFor technical support, check the log files in the logs/ directory.")
        input("\nPress Enter to continue...")
    def run(self):
        print("🚀 Welcome to the Real-Time Trading System!")
        print("Initializing components...")
        try:
            while True:
                self.show_menu()
                choice = input("\nSelect option: ").strip()
                if choice == '0':
                    print("👋 Shutting down Trading System...")
                    if self.warning_system.is_running:
                        self.warning_system.stop_monitoring()
                    break
                elif choice == '1':
                    self.portfolio_menu()
                elif choice == '2':
                    self.market_scanner_menu()
                elif choice == '3':
                    self.market_scanner_menu()
                elif choice == '4':
                    self.warning_system_menu()
                elif choice == '5':
                    self.neural_network_menu()
                elif choice == '6':
                    self.show_system_status()
                elif choice == '7':
                    self.settings_menu()
                elif choice == '8':
                    self.show_help()
                else:
                    print("❌ Invalid option. Please try again.")
        except KeyboardInterrupt:
            print("\n\n🛑 Interrupted by user")
            if self.warning_system.is_running:
                self.warning_system.stop_monitoring()
        except Exception as e:
            print(f"\n❌ Application error: {str(e)}")
            self.logger.error(f"Application error: {str(e)}")
        finally:
            print("✅ Trading System shutdown complete.")
def main():
    parser = argparse.ArgumentParser(description='Real-Time Trading System')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       default='INFO', help='Set logging level')
    args = parser.parse_args()
    setup_logging(args.log_level)
    try:
        app = TradingSystemApp()
        app.run()
    except Exception as e:
        logger = get_logger(__name__)
        logger.critical(f"Failed to start application: {str(e)}")
        print(f"❌ Failed to start application: {str(e)}")
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())