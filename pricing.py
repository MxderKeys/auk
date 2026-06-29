import random
from typing import List
from models import Lot

class LotFactory:
    """Фабрика для генерации лотов со сложным ценообразованием."""
    ITEM_TEMPLATES = [
        ("Комплект гоночных шин Slick", 400, 600),
        ("Карбоновая тормозная система", 800, 1200),
        ("Койловеры спортивной подвески", 1200, 2000),
        ("Программируемый ЭБУ двигателя", 1000, 1500),
        ("Телеметрический комплекс", 1500, 3000),
        ("Датчик давления в шинах (профи)", 50, 120),
        ("Кованый колесный диск", 300, 500),
        ("Спортивное сиденье-ковш FIA", 450, 700),
        ("Многоточечные ремни безопасности", 150, 250),
        ("Система пожаротушения болида", 350, 600),
        ("Аэродинамический спойлер Carbon", 600, 1100),
        ("Радиатор увеличенного объема", 250, 400),
        ("Усиленный стабилизатор поперечной устойчивости", 180, 300),
        ("Гоночный комбинезон пилота", 500, 900),
        ("Шлем с переговорным устройством", 700, 1300),
        ("Цифровая приборная панель данных", 400, 800),
        ("Выхлопная система прямоточная", 500, 950),
        ("Керамическое сцепление в сборе", 350, 650),
        ("Дифференциал повышенного трения (LSD)", 900, 1600),
        ("Масляный интеркулер трансмиссии", 200, 350)
    ]

    @staticmethod
    def create_simulated_lots(count: int = 20) -> List[Lot]:
        lots = []
        for i in range(1, count + 1):
            template_name, min_val, max_val = LotFactory.ITEM_TEMPLATES[(i - 1) % len(LotFactory.ITEM_TEMPLATES)]
            
            base_market = round(random.uniform(min_val, max_val), 2)
            quantity = random.randint(1, 3)
            total_market_value = round(base_market * quantity, 2)
            
            total_starting_price = round(total_market_value * random.uniform(1.25, 1.40), 2)
            
            total_reserve_price = round(total_market_value * random.uniform(0.45, 0.55), 2)
            
            name = f"{template_name} (x{quantity})" if quantity > 1 else template_name
            
            lots.append(Lot(
                lot_id=i,
                name=name,
                quantity=quantity,
                market_value=total_market_value,
                starting_price=total_starting_price,
                reserve_price=total_reserve_price
            ))
        return lots