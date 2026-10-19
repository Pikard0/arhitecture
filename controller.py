"""
Модуль контролера таксі.
Демонструє Dependency Inversion Principle (DIP).
"""
from typing import List, Optional
from interfaces import INotifier, IPaymentMethod
from models import Client, BaseDriver
from trip import Trip, TripReceiptGenerator


class TaxiController:
    """
    DIP (Принцип інверсії залежностей): Клас TaxiController
    залежить від абстракції INotifier, а не від конкретного SmsNotifier.
    Також він приймає IPaymentMethod, не знаючи, чи це картка, чи готівка.
    """

    def __init__(self, notifier: INotifier, drivers: List[BaseDriver]):
        self.notifier = notifier
        self.drivers = drivers
        self.receipt_generator = TripReceiptGenerator()
        self.trips: List[Trip] = []
        self._next_id = 1
        print("[TaxiController.__init__] Контролер ініціалізовано")

    def process_order(self, client: Client, distance: float, payment_method: IPaymentMethod) -> Optional[Trip]:
        print(f"[TaxiController.process_order] Замовлення від {client.name}, distance={distance}")

        available_driver = next((d for d in self.drivers if d.is_available), None)

        if not available_driver:
            self.notifier.notify(client.phone, "Немає вільних авто.")
            return None

        cost = distance * 20.0
        payment_success = payment_method.process_payment(cost)

        if payment_success:
            available_driver.accept_order(self._next_id)
            trip = Trip(self._next_id, client, available_driver, distance, cost)
            self.trips.append(trip)

            self.receipt_generator.generate_receipt(trip)

            self.notifier.notify(client.phone, f"Авто виїхало! Вартість: {cost} грн.")
            self._next_id += 1
            return trip
        else:
            self.notifier.notify(client.phone, "Помилка оплати.")
            return None