from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTextEdit, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QLabel)
from PySide6.QtCore import Qt, QCoreApplication
from models import Lot
from agents import Agent
from auction_engine import DutchAuctionEngine
from pricing import LotFactory

class MainWindow(QMainWindow):
    def __init__(self, lots: list, agents: list, engine: DutchAuctionEngine):
        super().__init__()
        self.lots = lots
        self.agents = agents
        self.engine = engine

        self.setWindowTitle("Симуляция многоагентного голландского аукциона")
        self.resize(1100, 750)
        self.init_ui()
        self.setup_engine_callbacks()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        tables_layout = QVBoxLayout()
        
        tables_layout.addWidget(QLabel("<b>Мониторинг состояния лотов (Мин. 20)</b>"))
        self.lot_table = QTableWidget()
        self.lot_table.setColumnCount(6)
        self.lot_table.setHorizontalHeaderLabels(["ID", "Наименование лота", "Рынок", "Текущая цена", "Покупатель", "Статус"])
        self.lot_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tables_layout.addWidget(self.lot_table)

        tables_layout.addWidget(QLabel("<b>Торговые агенты и их эффективность</b>"))
        self.agent_table = QTableWidget()
        self.agent_table.setColumnCount(4)
        self.agent_table.setHorizontalHeaderLabels(["Имя агента", "Стратегия поведения", "Остаток бюджета", "Текущая прибыль"])
        self.agent_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tables_layout.addWidget(self.agent_table)

        # Правая панель: Текстовая консоль
        console_layout = QVBoxLayout()
        console_layout.addWidget(QLabel("<b>Консоль логов аукциона (В реальном времени)</b>"))
        
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMinimumWidth(450)
        console_layout.addWidget(self.console)

        self.start_button = QPushButton("Запустить голландский аукцион")
        self.start_button.setStyleSheet("font-weight: bold; height: 35px; background-color: #2b78e4; color: white;")
        self.start_button.clicked.connect(self.start_auction_simulation)
        console_layout.addWidget(self.start_button)

        main_layout.addLayout(tables_layout, stretch=3)
        main_layout.addLayout(console_layout, stretch=2)

        self.populate_initial_tables()

    def populate_initial_tables(self):
        self.lot_table.setRowCount(len(self.lots))
        for idx, lot in enumerate(self.lots):
            self.lot_table.setItem(idx, 0, QTableWidgetItem(str(lot.id)))
            self.lot_table.setItem(idx, 1, QTableWidgetItem(lot.name))
            self.lot_table.setItem(idx, 2, QTableWidgetItem(f"{lot.market_value:.2f}"))
            self.lot_table.setItem(idx, 3, QTableWidgetItem(f"{lot.starting_price:.2f}"))
            self.lot_table.setItem(idx, 4, QTableWidgetItem("-"))
            self.lot_table.setItem(idx, 5, QTableWidgetItem("Ожидание"))

        self.agent_table.setRowCount(len(self.agents))
        for idx, agent in enumerate(self.agents):
            self.agent_table.setItem(idx, 0, QTableWidgetItem(agent.name))
            self.agent_table.setItem(idx, 1, QTableWidgetItem(agent.strategy.get_name()))
            self.agent_table.setItem(idx, 2, QTableWidgetItem(f"{agent.budget:.2f}"))
            self.agent_table.setItem(idx, 3, QTableWidgetItem(f"{agent.total_profit:.2f}"))

    def setup_engine_callbacks(self):
        self.engine.log_callback = self.append_log
        self.engine.lot_update_callback = self.update_lot_ui
        self.engine.agent_update_callback = self.update_agent_ui
        self.engine.finished_callback = self.auction_finished

    def start_auction_simulation(self):
        self.start_button.setEnabled(False)
        self.console.clear()
        
        lots_count = len(self.lots)
        self.lots = LotFactory.create_simulated_lots(count=lots_count)
        self.engine.lots = self.lots  
        
        # Сбрасываем каждого агента
        for agent in self.agents:
            agent.reset()
            if hasattr(agent.strategy, 'total_lots'):
                agent.strategy.total_lots = lots_count
            
        self.populate_initial_tables()
        self.engine.run_auction()

    def append_log(self, text: str):
        self.console.append(text)
        QCoreApplication.processEvents()

    def update_lot_ui(self, lot: Lot):
        row = lot.id - 1
        self.lot_table.setItem(row, 3, QTableWidgetItem(f"{lot.current_price:.2f}"))
        if lot.is_sold:
            self.lot_table.setItem(row, 4, QTableWidgetItem(lot.buyer))
            self.lot_table.setItem(row, 5, QTableWidgetItem("Продан"))
        elif lot.current_price <= lot.reserve_price:
            self.lot_table.setItem(row, 5, QTableWidgetItem("Не продан (Резерв)"))
        else:
            self.lot_table.setItem(row, 5, QTableWidgetItem("Торги..."))
        
        QCoreApplication.processEvents()

    def update_agent_ui(self, agent: Agent):
        for row in range(self.agent_table.rowCount()):
            if self.agent_table.item(row, 0).text() == agent.name:
                self.agent_table.setItem(row, 2, QTableWidgetItem(f"{agent.budget:.2f}"))
                self.agent_table.setItem(row, 3, QTableWidgetItem(f"{agent.total_profit:.2f}"))
                break
        
        QCoreApplication.processEvents()

    def auction_finished(self):
        self.start_button.setEnabled(True)