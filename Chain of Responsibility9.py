"""
БЛОК 4. ПОВЕДІНКОВІ ШАБЛОНИ. Лабораторна робота №9.
Предметна область: Служба таксі.
Шаблони: Chain of Responsibility (Ланцюжок відповідальностей), Command (Команда).
"""
from abc import ABC, abstractmethod
from typing import Optional, Any
from models import Client


# CHAIN OF RESPONSIBILITY

class OrderValidationHandler(ABC):
    """
    Базовий клас обробника у ланцюжку відповідальностей для перевірки замовлення.
    Дозволяє передавати запит по ланцюжку наступному обробнику.
    """
    def __init__(self) -> None:
        self._next_handler: Optional['OrderValidationHandler'] = None

    def set_next(self, handler: 'OrderValidationHandler') -> 'OrderValidationHandler':
        """
        Встановлює наступного обробника в ланцюжку.
        Повертає переданого обробника для зручності побудови ланцюжка.
        """
        self._next_handler = handler
        return handler

    @abstractmethod
    def handle(self, request: dict) -> Optional[str]:
        """
        Абстрактний метод обробки запиту.
        Якщо обробник не може обробити запит, він передає його далі.
        """
        if self._next_handler:
            return self._next_handler.handle(request)
        return None


class AddressValidationHandler(OrderValidationHandler):
    """
    Конкретний обробник. Перевіряє, чи вказані коректні адреси посадки та висадки.
    """
    def handle(self, request: dict) -> Optional[str]:
        print(f"[AddressValidationHandler.handle] Перевірка адрес у запиті: {request}")
        if not request.get("pickup") or not request.get("destination"):
            return "Помилка: Не вказана адреса посадки або висадки."
        return super().handle(request)


class BlacklistHandler(OrderValidationHandler):
    """
    Конкретний обробник. Перевіряє, чи не знаходиться клієнт у чорному списку.
    """
    def handle(self, request: dict) -> Optional[str]:
        print(f"[BlacklistHandler.handle] Перевірка клієнта на наявність у чорному списку: {request.get('client_name')}")
        banned_users = ["Іван_Спамер", "Шахрай"]
        if request.get("client_name") in banned_users:
            return f"Помилка: Клієнт {request.get('client_name')} заблокований."
        return super().handle(request)


class DriverAvailabilityHandler(OrderValidationHandler):
    """
    Конкретний обробник. Перевіряє наявність вільних водіїв на лінії.
    """
    def handle(self, request: dict) -> Optional[str]:
        print(f"[DriverAvailabilityHandler.handle] Пошук вільних водіїв для тарифу: {request.get('tariff')}")
        if request.get("tariff") == "VIP":
            return "Помилка: Немає вільних авто для тарифу VIP."
        return super().handle(request)



class ICommand(ABC):
    """
    Загальний інтерфейс Команди.
    Інкапсулює запит як об'єкт, дозволяючи параметризувати клієнтів із різними запитами,
    ставити запити в чергу або підтримувати скасування операцій.
    """
    @abstractmethod
    def execute(self) -> None:
        """Виконує команду."""
        pass


class TaxiSystemReceiver:
    """
    Одержувач (Receiver).
    Містить реальну бізнес-логіку. Саме він знає, як виконати операції,
    пов'язані зі створенням чи скасуванням замовлення.
    """
    def create_order(self, client: Client, pickup: str, destination: str) -> None:
        print(f"[TaxiSystemReceiver.create_order] Створення замовлення для {client.name}. Маршрут: {pickup} -> {destination}.")

    def cancel_order(self, order_id: int, reason: str) -> None:
        print(f"[TaxiSystemReceiver.cancel_order] Скасування замовлення #{order_id}. Причина: {reason}.")


class CreateOrderCommand(ICommand):
    """
    Конкретна команда для створення замовлення таксі.
    Зв'язує дію з одержувачем (TaxiSystemReceiver).
    """
    def __init__(self, receiver: TaxiSystemReceiver, client: Client, pickup: str, destination: str):
        self._receiver = receiver
        self._client = client
        self._pickup = pickup
        self._destination = destination

    def execute(self) -> None:
        print(f"[CreateOrderCommand.execute] Виклик команди створення замовлення.")
        self._receiver.create_order(self._client, self._pickup, self._destination)


class CancelOrderCommand(ICommand):
    """
    Конкретна команда для скасування замовлення.
    """
    def __init__(self, receiver: TaxiSystemReceiver, order_id: int, reason: str):
        self._receiver = receiver
        self._order_id = order_id
        self._reason = reason

    def execute(self) -> None:
        print(f"[CancelOrderCommand.execute] Виклик команди скасування замовлення.")
        self._receiver.cancel_order(self._order_id, self._reason)


class DispatcherInvoker:
    """
    Ініціатор (Invoker).
    Зберігає команду та викликає її виконання. Не залежить від конкретних команд,
    працює через інтерфейс ICommand.
    """
    def __init__(self):
        self._history: list[ICommand] = []

    def execute_command(self, command: ICommand) -> None:
        """
        Виконує отриману команду та зберігає її в історію.
        """
        print("[DispatcherInvoker.execute_command] Ініціатор запускає команду на виконання.")
        command.execute()
        self._history.append(command)



if __name__ == "__main__":
    print(" Демонстрація Chain of Responsibility ")
    address_check = AddressValidationHandler()
    blacklist_check = BlacklistHandler()
    driver_check = DriverAvailabilityHandler()

    address_check.set_next(blacklist_check).set_next(driver_check)

    valid_request = {"client_name": "Андрій", "pickup": "Вокзал", "destination": "Центр", "tariff": "Standard"}
    print("\n[Запит 1]")
    result1 = address_check.handle(valid_request)
    print(f"Результат: {result1 if result1 else 'Замовлення успішно пройшло всі перевірки.'}")

    banned_request = {"client_name": "Іван_Спамер", "pickup": "Вокзал", "destination": "Центр", "tariff": "Standard"}
    print("\n[Запит 2]")
    result2 = address_check.handle(banned_request)
    print(f"Результат: {result2}")

    print("\n Демонстрація Command ")
    receiver = TaxiSystemReceiver()
    invoker = DispatcherInvoker()
    client = Client("Марія", "+380991234567")

    cmd_create = CreateOrderCommand(receiver, client, "Аеропорт", "Готелі")
    cmd_cancel = CancelOrderCommand(receiver, 1042, "Клієнт передумав")

    invoker.execute_command(cmd_create)

    invoker.execute_command(cmd_cancel)