"""
БЛОК 4. ПОВЕДІНКОВІ ШАБЛОНИ. Лабораторна робота №10.
Предметна область: Служба таксі.
Шаблони: Iterator (Ітератор), Mediator (Посередник).
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, List, Optional
from dataclasses import dataclass


# ШАБЛОН: ITERATOR

@dataclass
class TripRecord:
    """
    Сутність, що описує запис про поїздку в історії.

    Attributes:
        trip_id (int): Унікальний ідентифікатор поїздки.
        destination (str): Пункт призначення.
        cost (float): Вартість поїздки.
    """
    trip_id: int
    destination: str
    cost: float


class TripHistoryIterator:
    """
    Конкретний ітератор (Concrete Iterator) для обходу історії поїздок.
    Реалізує стандартний протокол ітератора Python.
    """

    def __init__(self, trips: List[TripRecord]) -> None:
        """
        Ініціалізує ітератор колекцією поїздок.
        """
        self._trips = trips
        self._position = 0

    def __iter__(self) -> TripHistoryIterator:
        """Повертає сам об'єкт ітератора."""
        return self

    def __next__(self) -> TripRecord:
        """
        Повертає наступний елемент колекції.
        Якщо елементи закінчилися, викликає виняток StopIteration.
        """
        if self._position < len(self._trips):
            trip = self._trips[self._position]
            print(f"[TripHistoryIterator.__next__] Отримання поїздки #{trip.trip_id} на позиції {self._position}")
            self._position += 1
            return trip
        else:
            raise StopIteration()


class ClientTripHistory:
    """
    Конкретна колекція (Concrete Iterable).
    Зберігає список поїздок клієнта та надає ітератор для їх обходу,
    приховуючи внутрішню реалізацію (наприклад, список це чи дерево).
    """

    def __init__(self) -> None:
        self._trips: List[TripRecord] = []

    def add_trip(self, trip: TripRecord) -> None:
        """Додає нову поїздку до історії."""
        print(f"[ClientTripHistory.add_trip] Додавання поїздки #{trip.trip_id} до історії.")
        self._trips.append(trip)

    def __iter__(self) -> TripHistoryIterator:
        """
        Створює та повертає об'єкт ітератора для поточної колекції.
        """
        print("[ClientTripHistory.__iter__] Створення ітератора для обходу історії поїздок.")
        return TripHistoryIterator(self._trips)


# ШАБЛОН: MEDIATOR

class IDispatcherMediator(ABC):
    """
    Інтерфейс Посередника (Mediator).
    Визначає метод для зв'язку між компонентами (клієнтами та водіями).
    """

    @abstractmethod
    def notify(self, sender: BaseTaxiComponent, event: str, payload: Any = None) -> None:
        """
        Метод для отримання сповіщень від компонентів.

        Args:
            sender (BaseTaxiComponent): Об'єкт, що відправив сповіщення.
            event (str): Назва події.
            payload (Any): Додаткові дані (наприклад, маршрут або ціна).
        """
        pass


class BaseTaxiComponent:
    """
    Базовий клас компонента (Component).
    Зберігає посилання на посередника (диспетчера), щоб мати змогу
    спілкуватися з іншими компонентами системи не напряму.
    """

    def __init__(self, mediator: Optional[IDispatcherMediator] = None) -> None:
        self._mediator = mediator

    @property
    def mediator(self) -> Optional[IDispatcherMediator]:
        return self._mediator

    @mediator.setter
    def mediator(self, mediator: IDispatcherMediator) -> None:
        self._mediator = mediator


class TaxiClientComponent(BaseTaxiComponent):
    """
    Конкретний компонент: Клієнт таксі.
    Спілкується лише з диспетчером (Mediator), не знаючи про конкретних водіїв.
    """

    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name

    def request_taxi(self, destination: str) -> None:
        """Запит на виклик таксі."""
        print(f"[TaxiClientComponent.request_taxi] Клієнт {self.name} замовляє таксі до: {destination}")
        if self.mediator:
            self.mediator.notify(self, "TAXI_REQUESTED", {"destination": destination})


class TaxiDriverComponent(BaseTaxiComponent):
    """
    Конкретний компонент: Водій таксі.
    Отримує замовлення від диспетчера та повідомляє йому про завершення поїздки.
    """

    def __init__(self, driver_name: str) -> None:
        super().__init__()
        self.driver_name = driver_name
        self.is_free = True

    def accept_order(self, destination: str) -> None:
        """Прийняття замовлення водієм."""
        print(f"[TaxiDriverComponent.accept_order] Водій {self.driver_name} прийняв замовлення до {destination}.")
        self.is_free = False

    def finish_trip(self) -> None:
        """Повідомлення про завершення поїздки."""
        print(f"[TaxiDriverComponent.finish_trip] Водій {self.driver_name} завершив поїздку.")
        self.is_free = True
        if self.mediator:
            self.mediator.notify(self, "TRIP_FINISHED", None)


class CentralDispatcher(IDispatcherMediator):
    """
    Конкретний посередник (Concrete Mediator).
    Координує взаємодію між клієнтами та водіями. Містить бізнес-логіку
    розподілу замовлень.
    """

    def __init__(self) -> None:
        self.clients: List[TaxiClientComponent] = []
        self.drivers: List[TaxiDriverComponent] = []

    def register_client(self, client: TaxiClientComponent) -> None:
        """Реєструє клієнта в системі диспетчерської."""
        self.clients.append(client)
        client.mediator = self

    def register_driver(self, driver: TaxiDriverComponent) -> None:
        """Реєструє водія в системі диспетчерської."""
        self.drivers.append(driver)
        driver.mediator = self

    def notify(self, sender: BaseTaxiComponent, event: str, payload: Any = None) -> None:
        """
        Обробляє події, що надходять від зареєстрованих компонентів.
        """
        print(f"[CentralDispatcher.notify] Диспетчер отримав подію '{event}' від {type(sender).__name__}")

        if event == "TAXI_REQUESTED":
            destination = payload.get("destination")
            # Шукаємо вільного водія
            free_driver = next((d for d in self.drivers if d.is_free), None)
            if free_driver:
                print("[CentralDispatcher.notify] Знайдено вільного водія. Передача замовлення...")
                free_driver.accept_order(destination)
            else:
                print("[CentralDispatcher.notify] Наразі немає вільних водіїв!")

        elif event == "TRIP_FINISHED":
            print("[CentralDispatcher.notify] Диспетчер оновив статус: водій знову вільний для нових замовлень.")


# ДЕМОНСТРАЦІЯ ЛАБОРАТОРНОЇ №10
if __name__ == "__main__":
    print(" Демонстрація Iterator ")
    history = ClientTripHistory()
    history.add_trip(TripRecord(1, "Залізничний вокзал", 150.0))
    history.add_trip(TripRecord(2, "Аеропорт", 450.0))
    history.add_trip(TripRecord(3, "ТЦ 'Екватор'", 80.0))

    print("\n[Обхід історії поїздок за допомогою ітератора]")
    for trip in history:
        print(f" -> Поїздка #{trip.trip_id}: {trip.destination} (Вартість: {trip.cost} грн)")

    print("\n Демонстрація Mediator ")
    dispatcher = CentralDispatcher()

    # Створюємо компоненти
    client1 = TaxiClientComponent("Олена")
    driver1 = TaxiDriverComponent("Василь (Skoda)")
    driver2 = TaxiDriverComponent("Микола (Renault)")

    # Реєструємо компоненти у посередника (Диспетчера)
    dispatcher.register_client(client1)
    dispatcher.register_driver(driver1)
    dispatcher.register_driver(driver2)

    # Клієнт робить запит (взаємодіє лише з диспетчером)
    print("\n[Тест 1: Запит таксі]")
    client1.request_taxi("Центральний парк")

    # Водій завершує поїздку (знову ж таки, сповіщає лише диспетчера)
    print("\n[Тест 2: Завершення поїздки]")
    driver1.finish_trip()