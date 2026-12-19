from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    def __init__(self, name):
        self.name = name

    def describe(self):
        print(self.name)

    @abstractmethod
    def pay(self, amount):
        """Выполнить оплату указанной суммы."""


class CardPayment(PaymentMethod):
    def __init__(self):
        super().__init__("Банковская карта")

    def pay(self, amount):
        return f"С карты списано {amount} руб."


class CashPayment(PaymentMethod):
    def __init__(self):
        super().__init__("Наличные")

    def pay(self, amount):
        return f"Принято наличными {amount} руб."


if __name__ == "__main__":
    try:
        PaymentMethod()
    except TypeError as error:
        print(error)

    for method in (CardPayment(), CashPayment()):
        method.describe()
        print(method.pay(100))
