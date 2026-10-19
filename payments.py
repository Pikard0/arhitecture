"""
Модуль методів оплати.
Демонструє принципи OCP та LSP.
"""
from interfaces import IPaymentMethod

class CashPayment(IPaymentMethod):
    """
    Оплата готівкою (OCP).
    LSP: Цей клас може безболісно замінити IPaymentMethod у будь-якій частині програми.
    """
    def process_payment(self, amount: float) -> bool:
        print(f"[CashPayment.process_payment] Оплата готівкою прийнята: сума={amount} грн")
        return True

class CardPayment(IPaymentMethod):
    """
    Оплата картою (OCP).
    Система відкрита для розширення (можна додати CryptoPayment),
    але закрита для модифікації.
    """
    def __init__(self, card_number: str):
        self.card_number = card_number

    def process_payment(self, amount: float) -> bool:
        print(f"[CardPayment.process_payment] Транзакція по карті {self.card_number}: сума={amount} грн")
        return True