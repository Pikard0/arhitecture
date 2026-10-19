"""
Модуль поїздки.
Демонструє Single Responsibility Principle (SRP).
"""
from models import Client, BaseDriver

class Trip:
    """
    SRP (Принцип єдиної відповідальності): Цей клас відповідає ТІЛЬКИ
    за зберігання даних конкретної поїздки. Він не займається друком чеків
    або розсилкою повідомлень.
    """
    def __init__(self, trip_id: int, client: Client, driver: BaseDriver, distance: float, cost: float):
        self.trip_id = trip_id
        self.client = client
        self.driver = driver
        self.distance = distance
        self.cost = cost
        print(f"[Trip.__init__] Створено поїздку #{trip_id}")

class TripReceiptGenerator:
    """
    SRP (Принцип єдиної відповідальності): Цей клас відповідає ТІЛЬКИ
    за генерацію та друк квитанцій (чеків) для поїздки. Зміна формату чека
    не вимагатиме змін у класі Trip.
    """
    def generate_receipt(self, trip: Trip) -> str:
        print(f"[TripReceiptGenerator.generate_receipt] Викликано для trip_id={trip.trip_id}")
        receipt = (
            f" ЧЕК ПОЇЗДКИ #{trip.trip_id} \n"
            f"Клієнт: {trip.client.name}\n"
            f"Водій: {trip.driver.name} (Авто: {trip.driver.car.model})\n"
            f"Дистанція: {trip.distance} км\n"
            f"До сплати: {trip.cost} грн\n"
            ""
        )
        print(receipt)
        return receipt