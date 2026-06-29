import sys
from PySide6.QtWidgets import QApplication
from ui import MainWindow
from pricing import LotFactory
from agents import Agent
from strategies import (WholesalerStrategy, HighValueHunterStrategy, 
                        DynamicPragmatistStrategy, StableRetailerStrategy, 
                        AggressiveScalperStrategy, AIAdaptiveSniperStrategy)
from auction_engine import DutchAuctionEngine

def main():
    app = QApplication(sys.argv)

    lots = LotFactory.create_simulated_lots(count=100)

    starting_capital = 25000.0
    agents = [
        Agent(name="Агент-Альфа", strategy=WholesalerStrategy(), initial_budget=starting_capital),
        Agent(name="Агент-Браво", strategy=HighValueHunterStrategy(), initial_budget=starting_capital),
        Agent(name="Агент-Чарли", strategy=DynamicPragmatistStrategy(), initial_budget=starting_capital),
        Agent(name="Агент-Дельта", strategy=StableRetailerStrategy(), initial_budget=starting_capital),
        Agent(name="Агент-Эхо", strategy=AggressiveScalperStrategy(), initial_budget=starting_capital),
        Agent(name="Агент-Фокстрот", strategy=AIAdaptiveSniperStrategy(), initial_budget=starting_capital)
    ]

    engine = DutchAuctionEngine(lots=lots, agents=agents, drop_rate=0.04, step_delay=0.02)

    window = MainWindow(lots=lots, agents=agents, engine=engine)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()