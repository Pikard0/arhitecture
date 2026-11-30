"""
Модуль структурних шаблонів.

"""
from interfaces import IPaymentMethod, INotifier
from abc import ABC, abstractmethod
from typing import List

class ExternalCryptoAPI:
    """
    Адаптований клас (Adaptee).
    Імітує сторонню бібліотеку або зовнішнє API для проведення криптовалютних транзакцій.
    Має інтерфейс, який несумісний з нашою системою (приймає крипто-гаманець та суму в BTC).
    """

    def make_transaction(self, wallet_address: str, btc_amount: float) -> str:
        """
        Проводить транзакцію у криптовалюті.

        Args:
            wallet_address (str): Адреса гаманця користувача.
            btc_amount (float): Сума списання у біткоїнах.

        Returns:
            str: Статус транзакції.
        """
        print(
            f"[ExternalCryptoAPI.make_transaction] Транзакція на {btc_amount:.6f} BTC з гаманця {wallet_address} успішна.")
        return "SUCCESS_TX_123"


class CryptoPaymentAdapter(IPaymentMethod):
    """
    Клас-адаптер (Adapter).
    Дозволяє використовувати ExternalCryptoAPI через стандартний інтерфейс IPaymentMethod.

    Attributes:
        wallet_address (str): Гаманець клієнта.
        crypto_api (ExternalCryptoAPI): Екземпляр стороннього сервісу.
        exchange_rate (float): Умовний курс обміну (грн за 1 BTC).
    """

    def __init__(self, wallet_address: str, crypto_api: ExternalCryptoAPI):
        self.wallet_address = wallet_address
        self.crypto_api = crypto_api
        self.exchange_rate = 1500000.0  # 1 BTC = 1 500 000 грн
        print(f"[CryptoPaymentAdapter.__init__] Створено адаптер для гаманця: {wallet_address}")

    def process_payment(self, amount: float) -> bool:
        """
        Реалізація методу інтерфейсу IPaymentMethod.
        Конвертує гривні у BTC та викликає специфічний метод стороннього API.

        Args:
            amount (float): Сума у гривнях.

        Returns:
            bool: True, якщо оплата успішна.
        """
        print(f"[CryptoPaymentAdapter.process_payment] Адаптація суми {amount} грн у BTC...")
        btc_amount = amount / self.exchange_rate

        result = self.crypto_api.make_transaction(self.wallet_address, btc_amount)
        return result.startswith("SUCCESS")


class NotificationAlert(object):
    """
    Базова абстракція (Abstraction) для системи розсилки повідомлень.
    Відділяє логіку формування типу повідомлення від його фактичної відправки (INotifier).

    Attributes:
        notifier (INotifier): Об'єкт-реалізатор (міст до конкретного способу відправки).
    """

    def __init__(self, notifier: INotifier):
        self.notifier = notifier

    def send(self, phone: str, text: str) -> None:
        """
        Базовий метод відправки повідомлення.

        Args:
            phone (str): Номер телефону клієнта.
            text (str): Текст повідомлення.
        """
        self.notifier.notify(phone, text)


class UrgentNotificationAlert(NotificationAlert):
    """
    Розширена абстракція (Refined Abstraction).
    Представляє термінове повідомлення (наприклад, водій запізнюється або ДТП).
    Модифікує поведінку базової абстракції, не чіпаючи саму реалізацію (INotifier).
    """

    def send(self, phone: str, text: str) -> None:
        """
        Форматує текст як терміновий та відправляє через існуючий міст.
        """
        print(f"[UrgentNotificationAlert.send] Підготовка термінового сповіщення для {phone}...")
        formatted_message = f"!!! ТЕРМІНОВО !!! {text.upper()}"
        self.notifier.notify(phone, formatted_message)


class IFleetComponent(ABC):
    """
    Абстрактний компонент для ієрархії автопарку (Composite).
    Визначає спільний інтерфейс як для окремих авто, так і для цілих відділень.
    """

    @abstractmethod
    def get_maintenance_cost(self) -> float:
        pass

    @abstractmethod
    def show_structure(self, indent: int = 0) -> None:
        pass


class SingleVehicle(IFleetComponent):
    """
    Листок (Leaf) у шаблоні Composite. Представляє окремий автомобіль,
    який не має дочірніх елементів.
    """

    def __init__(self, model: str, cost: float):
        self.model = model
        self.cost = cost
        print(f"[SingleVehicle.__init__] Створено авто: {model}, вартість обслуговування: {cost}")

    def get_maintenance_cost(self) -> float:
        print(f"[SingleVehicle.get_maintenance_cost] Вартість для {self.model}: {self.cost}")
        return self.cost

    def show_structure(self, indent: int = 0) -> None:
        print(" " * indent + f"- Авто: {self.model} ({self.cost} грн)")


class FleetDivision(IFleetComponent):
    """
    Композит (Composite). Відділення автопарку, яке може містити
    як окремі авто (SingleVehicle), так і інші відділення (FleetDivision).
    """

    def __init__(self, name: str):
        self.name = name
        self.children: List[IFleetComponent] = []
        print(f"[FleetDivision.__init__] Створено відділення: {name}")

    def add(self, component: IFleetComponent) -> None:
        print(f"[FleetDivision.add] Додавання компонента до {self.name}")
        self.children.append(component)

    def get_maintenance_cost(self) -> float:
        print(f"[FleetDivision.get_maintenance_cost] Обчислення загальної вартості для відділення {self.name}...")
        total = sum(child.get_maintenance_cost() for child in self.children)
        return total

    def show_structure(self, indent: int = 0) -> None:
        print(" " * indent + f"+ Відділення: {self.name}")
        for child in self.children:
            child.show_structure(indent + 2)


class CarModelFlyweight:
    """
    Пристосуванець (Flyweight).
    Зберігає внутрішній стан (спільні характеристики: бренд, модель, клас),
    який повторюється для сотень автомобілів, економлячи пам'ять.
    """

    def __init__(self, brand: str, model: str, category: str):
        self.brand = brand
        self.model = model
        self.category = category
        print(f"[CarModelFlyweight.__init__] Створено спільний стан (Flyweight): {brand} {model} ({category})")

    def render_info(self, license_plate: str, location: str) -> None:
        """
        Приймає зовнішній стан (номерний знак, локація) та об'єднує з внутрішнім.
        """
        print(f"[CarModelFlyweight.render_info] Авто {self.brand} {self.model} [{self.category}] "
              f"з номерами {license_plate} зараз знаходиться у {location}.")


class CarModelFactory:
    """
    Фабрика пристосуванців.
    Кешує створені об'єкти CarModelFlyweight і повертає існуючі замість створення нових.
    """
    _models = {}

    @classmethod
    def get_model(cls, brand: str, model: str, category: str) -> CarModelFlyweight:
        key = f"{brand}_{model}_{category}"
        if key not in cls._models:
            print(f"[CarModelFactory.get_model] Створення нового об'єкта Flyweight для ключа: {key}")
            cls._models[key] = CarModelFlyweight(brand, model, category)
        else:
            print(f"[CarModelFactory.get_model] Використання кешованого об'єкта Flyweight для ключа: {key}")
        return cls._models[key]


class TaxiVehicleContext:
    """
    Контекст автомобіля.
    Містить унікальний зовнішній стан (номер, локація) та посилання на Flyweight.
    """

    def __init__(self, license_plate: str, location: str, model_flyweight: CarModelFlyweight):
        self.license_plate = license_plate
        self.location = location
        self.model_flyweight = model_flyweight
        print(f"[TaxiVehicleContext.__init__] Створено контекст авто {license_plate}")

    def display(self) -> None:
        """Делегує вивід інформації пристосуванцю, передаючи зовнішній стан."""
        self.model_flyweight.render_info(self.license_plate, self.location)


class ITripCost(ABC):
    """
    Базовий інтерфейс компонента (Component).
    Визначає контракти для розрахунку вартості та отримання опису послуги.
    """

    @abstractmethod
    def get_cost(self) -> float:
        pass

    @abstractmethod
    def get_description(self) -> str:
        pass


class BaseTrip(ITripCost):
    """
    Конкретний компонент (ConcreteComponent).
    Представляє базову поїздку таксі без додаткових послуг.
    """

    def __init__(self, base_cost: float):
        self._base_cost = base_cost
        print(f"[BaseTrip.__init__] Створено базову поїздку з ціною {base_cost} грн.")

    def get_cost(self) -> float:
        print(f"[BaseTrip.get_cost] Отримання базової вартості: {self._base_cost}")
        return self._base_cost

    def get_description(self) -> str:
        return "Базова поїздка"


class TripDecorator(ITripCost):
    """
    Базовий декоратор (Decorator).
    Має посилання на об'єкт, який декорується (wrappee), і делегує йому виконання операцій.
    """

    def __init__(self, wrappee: ITripCost):
        self._wrappee = wrappee
        print("[TripDecorator.__init__] Ініціалізація базового декоратора.")

    def get_cost(self) -> float:
        return self._wrappee.get_cost()

    def get_description(self) -> str:
        return self._wrappee.get_description()


class ChildSeatDecorator(TripDecorator):
    """
    Конкретний декоратор (ConcreteDecorator).
    Додає до поїздки дитяче крісло, збільшуючи загальну вартість.
    """

    def get_cost(self) -> float:
        extra_cost = 50.0
        print(f"[ChildSeatDecorator.get_cost] Додано дитяче крісло (+{extra_cost} грн).")
        return self._wrappee.get_cost() + extra_cost

    def get_description(self) -> str:
        return self._wrappee.get_description() + ", дитяче крісло"


class WifiDecorator(TripDecorator):
    """
    Конкретний декоратор (ConcreteDecorator).
    Додає доступ до Wi-Fi у салоні авто.
    """

    def get_cost(self) -> float:
        extra_cost = 20.0
        print(f"[WifiDecorator.get_cost] Додано Wi-Fi (+{extra_cost} грн).")
        return self._wrappee.get_cost() + extra_cost

    def get_description(self) -> str:
        return self._wrappee.get_description() + ", Wi-Fi у салоні"


class IOrderProcessor(ABC):
    """
    Спільний інтерфейс (Subject) для реального об'єкта та заступника.
    Дозволяє клієнтському коду працювати з ними однаково.
    """

    @abstractmethod
    def process(self, client_name: str, distance: float) -> None:
        pass


class RealOrderProcessor(IOrderProcessor):
    """
    Реальний об'єкт (RealSubject).
    Виконує основну бізнес-логіку обробки замовлення.
    """

    def process(self, client_name: str, distance: float) -> None:
        print(f"[RealOrderProcessor.process] Обробка замовлення для '{client_name}' на {distance} км виконана успішно.")


class SecurityProxyOrderProcessor(IOrderProcessor):
    """
    Заступник (Proxy).
    Контролює доступ до RealOrderProcessor. У даному випадку перевіряє,
    чи не знаходиться клієнт у "чорному списку" (бан).
    """

    def __init__(self, real_processor: RealOrderProcessor):
        self._real_processor = real_processor
        self._banned_users = ["Іван_Спамер", "Неплатник_Олексій"]
        print("[SecurityProxyOrderProcessor.__init__] Заступник ініціалізовано, завантажено чорний список.")

    def process(self, client_name: str, distance: float) -> None:
        print(f"[SecurityProxyOrderProcessor.process] Перехоплення запиту. Перевірка доступу для '{client_name}'...")

        if client_name in self._banned_users:
            print(
                f"[SecurityProxyOrderProcessor.process] ВІДМОВА: Клієнт '{client_name}' знаходиться у чорному списку!")
        else:
            print(f"[SecurityProxyOrderProcessor.process] Доступ дозволено. Передача запиту до реального обробника.")
            self._real_processor.process(client_name, distance)
            self._log_access(client_name)

    def _log_access(self, client_name: str) -> None:
        """Додаткова відповідальність заступника — логування."""
        print(f"[SecurityProxyOrderProcessor._log_access] Замовлення клієнта '{client_name}' успішно залоговано.")