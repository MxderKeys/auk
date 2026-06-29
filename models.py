class Lot:
    def __init__(self, lot_id: int, name: str, quantity: int, market_value: float, starting_price: float, reserve_price: float):
        self.id = lot_id
        self.name = name
        self.quantity = quantity
        self.market_value = market_value      # Реальная рыночная стоимость (розница)
        self.starting_price = starting_price  # Начальная завышенная цена аукциона
        self.current_price = starting_price   # Текущая цена на шаге аукциона
        self.reserve_price = reserve_price    # Минимальная цена (ниже которой продавец не отдаст лот)
        self.buyer = None
        self.final_price = None
        self.is_sold = False