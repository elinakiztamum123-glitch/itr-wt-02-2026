class Product:
    """Товар магазина с ценой и фиксированной стоимостью доставки."""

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

    def delivery_cost(self):
        return 200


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


class User:
    """Покупатель, который может оставить отзыв о товаре."""

    def __init__(self, name):
        self.name = name

    def write_review(self, product, rating, text):
        review = Review(self, rating, text)
        product.add_review(review)
        return review


class Review:
    """Отзыв покупателя с текстом и оценкой товара."""

    def __init__(self, author, rating, text):
        self.author = author
        self.rating = rating
        self.text = text

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError("Rating must be an integer from 1 to 5.")
        self._rating = value

    def is_positive(self):
        return self.rating >= 4


class Cart:
    """Корзина с товарами, выбранными покупателем."""

    def __init__(self):
        self._products = []

    def add(self, product):
        self._products.append(product)

    def total(self):
        return sum(product.price + product.delivery_cost() for product in self._products)


if __name__ == "__main__":
    book = DigitalProduct("Электронная книга", 400)
    desk = HeavyProduct("Стол", 5000, 20)
    cart = Cart()
    for product in (book, desk):
        cart.add(product)
        print(f"{product.name}: доставка {product.delivery_cost()} руб.")
    print(f"Итого с доставкой: {cart.total()} руб.")
    review = User("Анна").write_review(book, 5, "Понятные примеры.")
    print(f"{review.author.name} пишет: {review.text} Оценка: {review.rating}/5.")
