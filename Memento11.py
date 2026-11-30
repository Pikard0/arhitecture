"""
БЛОК 4. ПОВЕДІНКОВІ ШАБЛОНИ. Лабораторна робота №11.
Предметна область: Служба таксі.
Шаблони: Memento (Хранитель), Observer (Спостерігач).
"""
from abc import ABC, abstractmethod
from typing import Any, List, Optional
import datetime


# ШАБЛОН: MEMENTO

class OrderMemento:
    """
    Хранитель (Memento).
    Зберігає знімок стану об'єкта (Замовлення).
    Цей клас є незмінним (immutable) ззовні, щоб гарантувати безпеку даних.
    """

    def __init__(self, pickup: str, destination: str, tariff: str) -> None:
        self._pickup = pickup
        self._destination = destination
        self._tariff = tariff
        self._date = str(datetime.datetime.now())
        print(f"[OrderMemento.__init__] Створено знімок замовлення: {self.get_name()}")

    def get_state(self) -> tuple[str, str, str]:
        """Повертає збережений стан для відновлення."""
        return self._pickup, self._destination, self._tariff

    def get_name(self) -> str:
        """Повертає описову назву знімка (для історії)."""
        return f"{self._date} / [{self._tariff}] {self._pickup} -> {self._destination}"


class TaxiOrderOriginator:
    """
    Творець (Originator).
    Клас замовлення, стан якого може змінюватися. Має можливість створювати
    знімки свого стану (Memento) та відновлювати свій стан із них.
    """

    def __init__(self, pickup: str, destination: str, tariff: str) -> None:
        self._pickup = pickup
        self._destination = destination
        self._tariff = tariff
        print(
            f"[TaxiOrderOriginator.__init__] Початкове замовлення: {self._pickup} -> {self._destination} ({self._tariff})")

    def set_state(self, pickup: str, destination: str, tariff: str) -> None:
        """Змінює поточний стан замовлення (наприклад, клієнт редагує маршрут)."""
        print(f"[TaxiOrderOriginator.set_state] Зміна стану замовлення: {pickup} -> {destination} ({tariff})")
        self._pickup = pickup
        self._destination = destination
        self._tariff = tariff

    def save(self) -> OrderMemento:
        """Створює знімок поточного стану (Memento)."""
        print("[TaxiOrderOriginator.save] Збереження поточного стану у Memento...")
        return OrderMemento(self._pickup, self._destination, self._tariff)

    def restore(self, memento: OrderMemento) -> None:
        """Відновлює стан із переданого знімка (Memento)."""
        self._pickup, self._destination, self._tariff = memento.get_state()
        print(
            f"[TaxiOrderOriginator.restore] Стан відновлено з Memento: {self._pickup} -> {self._destination} ({self._tariff})")

    def __str__(self) -> str:
        return f"Поточне замовлення: {self._pickup} -> {self._destination} [Тариф: {self._tariff}]"


class OrderHistoryCaretaker:
    """
    Опікун (Caretaker).
    Відповідає за збереження історії знімків стану (Memento).
    Не має доступу до внутрішнього стану Memento.
    """

    def __init__(self, originator: TaxiOrderOriginator) -> None:
        self._mementos: List[OrderMemento] = []
        self._originator = originator
        print("[OrderHistoryCaretaker.__init__] Ініціалізація опікуна історії замовлення.")

    def backup(self) -> None:
        """Зберігає поточний стан Творця (Originator) в історію."""
        print("[OrderHistoryCaretaker.backup] Виконання бекапу стану...")
        self._mementos.append(self._originator.save())

    def undo(self) -> None:
        """Відновлює стан Творця (Originator) до попереднього."""
        if not len(self._mementos):
            print("[OrderHistoryCaretaker.undo] Історія порожня, немає чого скасовувати.")
            return

        memento = self._mementos.pop()
        print(f"[OrderHistoryCaretaker.undo] Скасування змін, відновлення до: {memento.get_name()}")
        try:
            self._originator.restore(memento)
        except Exception:
            self.undo()

    def show_history(self) -> None:
        """Виводить історію збережених знімків."""
        print("\n[OrderHistoryCaretaker.show_history] Історія змін замовлення:")
        for memento in self._mementos:
            print(f" - {memento.get_name()}")


# ШАБЛОН: OBSERVER

class IObserver(ABC):
    """
    Інтерфейс Спостерігача (Subscriber/Observer).
    Визначає метод update, який викликається Суб'єктом при зміні стану.
    """

    @abstractmethod
    def update(self, event_type: str, context: Any) -> None:
        """
        Метод реакції на подію.

        Args:
            event_type (str): Тип події (наприклад, 'SURGE_PRICING', 'PROMO_CODE').
            context (Any): Додаткові дані події.
        """
        pass


class TaxiPlatformSubject:
    """
    Суб'єкт (Publisher/Subject).
    Центральна платформа, яка керує списком підписників і розсилає їм сповіщення.
    """

    def __init__(self) -> None:
        self._observers: List[IObserver] = []
        print("[TaxiPlatformSubject.__init__] Платформу ініціалізовано, готово до прийому підписників.")

    def attach(self, observer: IObserver) -> None:
        """Додає нового спостерігача до списку підписок."""
        print(f"[TaxiPlatformSubject.attach] Підключення нового спостерігача: {type(observer).__name__}")
        self._observers.append(observer)

    def detach(self, observer: IObserver) -> None:
        """Видаляє спостерігача зі списку підписок."""
        if observer in self._observers:
            print(f"[TaxiPlatformSubject.detach] Відключення спостерігача: {type(observer).__name__}")
            self._observers.remove(observer)

    def notify(self, event_type: str, context: Any) -> None:
        """
        Сповіщає всіх зареєстрованих спостерігачів про подію.
        """
        print(f"\n[TaxiPlatformSubject.notify] РОЗСИЛКА ПОДІЇ '{event_type}' всім підписникам...")
        for observer in self._observers:
            observer.update(event_type, context)

    def trigger_event(self, event_type: str, context: Any) -> None:
        """Метод для імітації виникнення певної системної події (зміна ціни, промо тощо)."""
        print(f"[TaxiPlatformSubject.trigger_event] У системі відбулася зміна: {event_type}")
        self.notify(event_type, context)


class ClientObserver(IObserver):
    """
    Конкретний спостерігач: Клієнт.
    Реагує на події платформи, що актуальні для клієнтів (знижки, тарифи).
    """

    def __init__(self, name: str) -> None:
        self.name = name

    def update(self, event_type: str, context: Any) -> None:
        print(f"[ClientObserver.update] Клієнт {self.name} отримав сповіщення '{event_type}'. Дані: {context}")


class DriverObserver(IObserver):
    """
    Конкретний спостерігач: Водій.
    Реагує на події платформи, що актуальні для водіїв (затори, бонуси).
    """

    def __init__(self, name: str) -> None:
        self.name = name

    def update(self, event_type: str, context: Any) -> None:
        print(f"[DriverObserver.update] Водій {self.name} отримав сповіщення '{event_type}'. Дані: {context}")


# ДЕМОНСТРАЦІЯ ЛАБОРАТОРНОЇ №11

if __name__ == "__main__":
    print("=== Демонстрація Memento ===")
    originator = TaxiOrderOriginator("Дім", "Робота", "Economy")
    caretaker = OrderHistoryCaretaker(originator)

    # Зберігаємо початковий стан
    caretaker.backup()

    # Клієнт змінює адресу (вирішив заїхати в магазин)
    originator.set_state("Дім", "Магазин 'АТБ'", "Economy")
    caretaker.backup()

    # Клієнт змінює тариф на комфорт
    originator.set_state("Дім", "Магазин 'АТБ'", "Comfort")

    print("\n[Поточний стан]")
    print(originator)

    caretaker.show_history()

    print("\n[Скасування змін (Undo)]")
    caretaker.undo()
    print(originator)

    print("\n[Скасування змін ще раз (Undo)]")
    caretaker.undo()
    print(originator)

    print("\n=== Демонстрація Observer ===")
    platform = TaxiPlatformSubject()

    client1 = ClientObserver("Олена")
    client2 = ClientObserver("Максим")
    driver1 = DriverObserver("Василь")

    # Підписка на платформу
    platform.attach(client1)
    platform.attach(client2)
    platform.attach(driver1)

    # Системна подія 1: Підвищений попит
    platform.trigger_event("SURGE_PRICING", {"multiplier": 1.5, "zone": "Центр"})

    # Відписуємо одного клієнта
    platform.detach(client2)

    # Системна подія 2: Промокод на вихідні
    platform.trigger_event("PROMO_CODE", {"code": "WEEKEND20", "discount_pct": 20})