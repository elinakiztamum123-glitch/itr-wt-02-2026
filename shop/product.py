from abc import ABC, abstractmethod


class Product(ABC):
    """Товар магазина с ценой и отзывами покупателей."""

    def __init__(self, name, price):
        self.name = name
        self.price = price
        self._reviews = []

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if type(value) not in (int, float) or not value > 0:
            raise ValueError("Price must be a positive number.")
        self._price = value

    def add_review(self, review):
        self._reviews.append(review)

    @abstractmethod
    def delivery_cost(self):
        """Рассчитать стоимость доставки товара."""


class DigitalProduct(Product):
    """Цифровой товар, который покупатель получает без платы за доставку."""

    def delivery_cost(self):
        return 0


class HeavyProduct(Product):
    """Тяжёлый товар, стоимость доставки которого зависит от веса."""

    def __init__(self, name, price, weight_kg):
        super().__init__(name, price)
        if weight_kg <= 0:
            raise ValueError("Weight must be positive.")
        self.weight_kg = weight_kg

    def delivery_cost(self):
        return 50 * self.weight_kg
