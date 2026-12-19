from shop.cart import Cart
from shop.product import DigitalProduct, HeavyProduct
from shop.user import User as Customer


if __name__ == "__main__":
    book = DigitalProduct("Электронная книга", 400)
    desk = HeavyProduct("Стол", 5000, 20)
    cart = Cart()
    for product in (book, desk):
        cart.add(product)
        print(f"{product.name}: доставка {product.delivery_cost()} руб.")
    print(cart)
    review = Customer("Анна").write_review(book, 5, "Понятные примеры.")
    print(f"{review.author.name} пишет: {review.text} Оценка: {review.rating}/5.")
