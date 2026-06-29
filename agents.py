from typing import List
from models import Lot
from strategies import BiddingStrategy

class Agent:
    def __init__(self, name: str, strategy: BiddingStrategy, initial_budget: float):
        self.name = name
        self.strategy = strategy
        self.initial_budget = initial_budget
        self.budget = initial_budget
        self.purchased_lots: List[Lot] = []
        self.total_profit = 0.0  

    def reset(self):
        self.budget = self.initial_budget
        self.purchased_lots = []
        self.total_profit = 0.0

    def evaluate_lot(self, lot: Lot, current_price: float) -> bool:
        return self.strategy.should_buy(current_price, lot, self.budget)

    def buy_lot(self, lot: Lot, price: float):
        self.budget -= price
        lot.buyer = self.name
        lot.final_price = price
        lot.is_sold = True
        self.purchased_lots.append(lot)
        self.total_profit += (lot.market_value - price)