from abc import ABC, abstractmethod
from models import Lot

class BiddingStrategy(ABC):
    @abstractmethod
    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class WholesalerStrategy(BiddingStrategy):
    """Оптовик: ориентируется на количество товаров в лоте."""
    def get_name(self) -> str:
        return "Оптовик"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        threshold = 0.80 if lot.quantity > 1 else 0.60
        return current_price <= lot.market_value * threshold and current_price <= budget


class HighValueHunterStrategy(BiddingStrategy):
    def get_name(self) -> str:
        return "Охотник за сокровищами"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        threshold = 0.78 if lot.market_value > 1500 else 0.55
        return current_price <= lot.market_value * threshold and current_price <= budget


class DynamicPragmatistStrategy(BiddingStrategy):
    """Динамический прагматик: меняет стратегию в зависимости от остатка личного бюджета."""
    def get_name(self) -> str:
        return "Динамический прагматик"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        threshold = 0.75 if budget > 10000 else 0.62
        return current_price <= lot.market_value * threshold and current_price <= budget


class StableRetailerStrategy(BiddingStrategy):
    """Стабильный ретейлер: держит фиксированную среднюю планку маржинальности."""
    def get_name(self) -> str:
        return "Стабильный ретейлер"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        return current_price <= lot.market_value * 0.72 and current_price <= budget


class AggressiveScalperStrategy(BiddingStrategy):
    """Агрессивный перекупщик: готов брать дорого, но важна минимальная чистая маржа в деньгах."""
    def get_name(self) -> str:
        return "Агрессивный перекупщик"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        potential_profit = lot.market_value - current_price
        return current_price <= lot.market_value * 0.85 and potential_profit >= 300.0 and current_price <= budget


class AIAdaptiveSniperStrategy(BiddingStrategy):
    """
    Типо ИИ: Использует систему обратной связи (Feedback Loop).
    Следит за темпом аукциона и динамически регулирует планку маржинальности,
    чтобы гарантированно распределить капитал по всей длине торгов и максимизировать прибыль.
    """
    def __init__(self, total_lots: int = 50):
        self.total_lots = total_lots  # Динамически обновляется из UI
        self.max_budget = None

    def get_name(self) -> str:
        return "ИИ-Управляющий портфелем"

    def should_buy(self, current_price: float, lot: Lot, budget: float) -> bool:
        if current_price > budget:
            return False

        # Фиксируем стартовый капитал при первом лоте
        if lot.id == 1 and current_price == lot.starting_price:
            self.max_budget = budget

        if self.max_budget is None:
            self.max_budget = budget

        mv = lot.market_value
        
        # 1. Расчет прогресса системы
        auction_progress = lot.id / self.total_lots if self.total_lots > 0 else 0.5
        current_cash_ratio = budget / self.max_budget if self.max_budget > 0 else 0.0
        
        # Идеальный остаток денег на данном этапе (линейный график)
        target_cash_ratio = 1.0 - auction_progress
        
        # Расхождение: если > 0 — у нас избыток денег, если < 0 — мы тратим слишком быстро
        divergence = current_cash_ratio - target_cash_ratio

        # 2. Динамическое управление целевой маржой
        # Базовая идеальная маржа — 26%. 
        # Если мы перерасходовали средства (divergence < 0), планка маржи жестко взлетает вверх (до 38%).
        # Если у нас скопился лишний кэш (divergence > 0), планка плавно опускается (но не ниже 20%).
        min_acceptable_margin = 0.26 - (divergence * 0.30)
        min_acceptable_margin = max(0.20, min(0.38, min_acceptable_margin))

        # 3. Симуляция триггеров конкурентов
        scalper_trigger = min(mv * 0.85, mv - 300.0) if (mv * 0.85 >= mv - 300.0) else 0.0
        wholesaler_trigger = mv * 0.80 if lot.quantity > 1 else mv * 0.60
        hunter_trigger = mv * 0.78 if mv > 1500 else mv * 0.55
        pragmatist_trigger = mv * 0.75 
        retailer_trigger = mv * 0.72

        max_competitor_price = max(
            scalper_trigger, wholesaler_trigger, hunter_trigger, pragmatist_trigger, retailer_trigger
        )

        # Вычисляем точку опережения (на 1 шаг выше конкурентов)
        price_step = round(lot.starting_price * 0.04, 2)
        intercept_price = max_competitor_price + price_step

        # Ожидаемая маржа при перехвате
        predicted_margin = (mv - intercept_price) / mv if mv > 0 else 0.0

        # Если сделка на опережение выгодна — перехватываем
        if predicted_margin >= min_acceptable_margin and current_price <= intercept_price:
            return True

        # Если никто не позарился, забираем сами, как только цена упадет до нашей нормы прибыли
        current_margin = (mv - current_price) / mv if mv > 0 else 0.0
        return current_margin >= min_acceptable_margin