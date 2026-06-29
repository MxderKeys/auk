import time
import random
from typing import List, Callable
from models import Lot
from agents import Agent

class DutchAuctionEngine:
    def __init__(self, lots: List[Lot], agents: List[Agent], drop_rate: float = 0.05, step_delay: float = 0.05):
        self.lots = lots
        self.agents = agents
        self.drop_rate = drop_rate    
        self.step_delay = step_delay  
        
        self.log_callback: Callable[[str], None] = None
        self.lot_update_callback: Callable[[Lot], None] = None
        self.agent_update_callback: Callable[[Agent], None] = None
        self.finished_callback: Callable[[], None] = None

    def _log(self, text: str):
        if self.log_callback:
            self.log_callback(text)

    def run_auction(self):
        self._log("=== НАЧАЛО СИМУЛЯЦИИ ГОЛЛАНДСКОГО АУКЦИОНА ===\n")
        
        for lot in self.lots:
            self._log(f"Выставляется Лот N{lot.id}: {lot.name}")
            self._log(f"   Рыночная цена: {lot.market_value:.2f} | Старт аукциона с: {lot.starting_price:.2f}")
            self._log(f"   Резервный лимит продавца: {lot.reserve_price:.2f}")
            
            lot.current_price = lot.starting_price
            lot_sold = False
            
            while lot.current_price >= lot.reserve_price:
                if self.lot_update_callback:
                    self.lot_update_callback(lot)
                
                self._log(f"   -> Текущая цена: {lot.current_price:.2f}")
                
                bidding_agents = []
                for agent in self.agents:
                    if agent.evaluate_lot(lot, lot.current_price):
                        bidding_agents.append(agent)
                
                if bidding_agents:
                    winner_agent = random.choice(bidding_agents)
                    if len(bidding_agents) > 1:
                        names = ", ".join([a.name for a in bidding_agents])
                        self._log(f"   [КОЛЛИЗИЯ] Претенденты на покупку: [{names}]. Случайный выбор: {winner_agent.name}")
                    
                    winner_agent.buy_lot(lot, lot.current_price)
                    self._log(f"   [ОДОБРЕНО] Лот N{lot.id} куплен агентом {winner_agent.name} за {lot.current_price:.2f}!")
                    self._log(f"   Маржинальная прибыль агента: {(lot.market_value - lot.current_price):.2f}\n")
                    
                    if self.agent_update_callback:
                        self.agent_update_callback(winner_agent)

                    if self.lot_update_callback:
                        self.lot_update_callback(lot)
                    lot_sold = True
                    break
                
                decrement = round(lot.starting_price * self.drop_rate, 2)
                lot.current_price = round(lot.current_price - decrement, 2)
                time.sleep(self.step_delay)
            
            if not lot_sold:
                lot.is_sold = False
                self._log(f"   [СНЯТО] Лот N{lot.id} снят с торгов. Цена опустилась ниже резерва ({lot.reserve_price:.2f}) без предложений.\n")
                if self.lot_update_callback:
                    self.lot_update_callback(lot)
                    
        self._log("==========================================")
        self._log("=== СИМУЛЯЦИЯ ЗАВЕРШЕНА. ИТОГОВЫЙ ОТЧЕТ ===")
        self._log("==========================================\n")
        
        for agent in self.agents:
            self._log(f"Покупатель: {agent.name} ({agent.strategy.get_name()})")
            self._log(f"   Оставшийся оборотный бюджет: {agent.budget:.2f}")
            self._log(f"   Выкуплено позиций: {len(agent.purchased_lots)}")
            self._log(f"   Суммарная чистая прибыль: {agent.total_profit:.2f}")
            if agent.purchased_lots:
                purchases = ", ".join([f"N{l.id}" for l in agent.purchased_lots])
                self._log(f"   Идентификаторы выигранных лотов: [{purchases}]")
            self._log("-" * 30)
            
        if self.finished_callback:
            self.finished_callback()