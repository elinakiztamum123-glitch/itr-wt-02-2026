class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("Balance cannot be negative.")
        self._balance = value

    def deposit(self, amount):
        if amount < 0:
            raise ValueError("Deposit cannot be negative.")
        self.balance += amount

    def withdraw(self, amount):
        if amount < 0:
            raise ValueError("Withdrawal cannot be negative.")
        self.balance -= amount


class Shape:
    def area(self):
        raise NotImplementedError("Subclasses must implement area().")


class Circle(Shape):
    PI = 3.14

    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return self.PI * self.radius ** 2


class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height


class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author


class Library:
    def __init__(self):
        self._books = []

    def add_book(self, book):
        if not isinstance(book, Book):
            raise TypeError("Expected a Book instance.")
        self._books.append(book)

    def find_by_author(self, author):
        return [book for book in self._books if book.author == author]

    def count(self):
        return len(self._books)


if __name__ == "__main__":
    account = BankAccount("Анна", 100)
    account.deposit(50)
    account.withdraw(20)
    print(f"{account.owner}, баланс: {account.balance}")

    for shape in (Circle(1), Rectangle(2, 5)):
        print(shape.area())

    library = Library()
    library.add_book(Book("Капитанская дочка", "Пушкин"))
    print(f"Книг в библиотеке: {library.count()}")
    for book in library.find_by_author("Пушкин"):
        print(book.title)
