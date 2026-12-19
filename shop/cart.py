from .product import Product


class Cart:
    """Корзина с товарами, выбранными покупателем."""

    def __init__(self):
        self._products = []

    def add(self, product: Product):
        self._products.append(product)

    def total(self):
        return sum(product.price + product.delivery_cost() for product in self._products)

    def __len__(self):
        return len(self._products)

    def __str__(self):
        return f"Товаров в корзине: {len(self)}. Итого с доставкой: {self.total()} руб."
