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
