import logging
from typing import Dict, List, Optional
from fast_portfolio_manager import FastPortfolioManager
class PortfolioManager:
    def __init__(self, data_fetcher=None):
        self.logger = logging.getLogger(__name__)
        self.fast_manager = FastPortfolioManager()
        self.portfolios = self.fast_manager.portfolios
        self.logger.info("Mock Portfolio Manager initialized")
    def get_portfolio_summary(self, user_id: str) -> Optional[Dict]:
        return self.fast_manager.get_portfolio_summary(user_id)
    def get_user_positions(self, user_id: str) -> List[Dict]:
        return self.fast_manager.get_user_positions(user_id)
    def add_position(self, user_id: str, symbol: str, exchange: str, quantity: int, avg_cost: float) -> bool:
        return self.fast_manager.add_position(user_id, symbol, exchange, quantity, avg_cost)
    def remove_position(self, user_id: str, symbol: str, exchange: str, quantity: Optional[int] = None) -> bool:
        return self.fast_manager.remove_position(user_id, symbol, exchange, quantity)
    def update_portfolio_prices(self, user_id: str):
        try:
            self.logger.info(f"Updating real prices for portfolio {user_id}")
            if user_id not in self.portfolios:
                return
            from data_fetcher import DataFetcher
            data_fetcher = DataFetcher()
            for position in self.portfolios[user_id]:
                try:
                    current_price = data_fetcher.get_current_price(position['symbol'], position['exchange'])
                    if current_price > 0:
                        position['current_price'] = current_price
                        position['market_value'] = position['quantity'] * current_price
                        position['unrealized_pnl'] = position['market_value'] - position['total_cost']
                        position['unrealized_pnl_percent'] = (position['unrealized_pnl'] / position['total_cost']) * 100
                except Exception as e:
                    self.logger.warning(f"Error updating price for {position['symbol']}: {e}")
                    continue
            self.fast_manager.save_portfolios()
            self.logger.info(f"Portfolio prices updated for {user_id}")
        except Exception as e:
            self.logger.error(f"Error updating portfolio prices for {user_id}: {e}")
    def calculate_portfolio_performance(self, user_id: str) -> Dict:
        summary = self.get_portfolio_summary(user_id)
        if not summary:
            return {}
        return {
            'total_return_percent': summary.get('total_unrealized_pnl_percent', 0),
            'total_return_amount': summary.get('total_unrealized_pnl', 0),
            'total_invested': summary.get('total_invested', 0),
            'total_value': summary.get('total_market_value', 0),
            'positions_count': summary.get('total_positions', 0)
        }