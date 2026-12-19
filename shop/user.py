from .review import Review


class User:
    """Покупатель, который может оставить отзыв о товаре."""

    def __init__(self, name):
        self.name = name

    def write_review(self, product, rating, text):
        review = Review(self, rating, text)
        product.add_review(review)
        return review
