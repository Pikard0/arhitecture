"""
БЛОК 4. ПОВЕДІНКОВІ ШАБЛОНИ. Лабораторна робота №12.
Предметна область: Служба таксі.
Шаблони: State (Стан), Strategy (Стратегія).
"""
from abc import ABC, abstractmethod
from typing import Optional


# ШАБЛОН: STATE

class DriverContext:
    """
    Контекст (Context).
    Зберігає посилання на поточний стан водія та делегує йому виконання
    запитів, пов'язаних із зміною статусу або прийняттям замовлення.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._state: Optional['IDriverState'] = None
        self.set_state(OfflineState())
        print(f"[DriverContext.__init__] Водія '{self.name}' створено. Початковий стан: {type(self._state).__name__}")

    def set_state(self, state: 'IDriverState') -> None:
        """Змінює поточний стан водія."""
        self._state = state
        self._state.context = self

    def accept_order(self, destination: str) -> None:
        """Делегує обробку замовлення поточному стану."""
        if self._state:
            self._state.accept_order(destination)

    def finish_trip(self) -> None:
        """Делегує завершення поїздки поточному стану."""
        if self._state:
            self._state.finish_trip()

    def go_offline(self) -> None:
        """Делегує перехід в оффлайн поточному стану."""
        if self._state:
            self._state.go_offline()

    def go_online(self) -> None:
        """Делегує вихід на лінію поточному стану."""
        if self._state:
            self._state.go_online()


class IDriverState(ABC):
    """
    Базовий інтерфейс Стану (State).
    Визначає методи, які повинні реалізувати всі конкретні стани водія.
    """

    @property
    def context(self) -> DriverContext:
        return self._context

    @context.setter
    def context(self, context: DriverContext) -> None:
        self._context = context

    @abstractmethod
    def accept_order(self, destination: str) -> None:
        pass

    @abstractmethod
    def finish_trip(self) -> None:
        pass

    @abstractmethod
    def go_offline(self) -> None:
        pass

    @abstractmethod
    def go_online(self) -> None:
        pass


class FreeState(IDriverState):
    """Конкретний стан: Водій вільний (чекає на замовлення)."""

    def accept_order(self, destination: str) -> None:
        print(
            f"[FreeState.accept_order] Водій {self.context.name} ПРИЙМАЄ замовлення до '{destination}'. Перехід у статус 'Зайнятий'.")
        self.context.set_state(BusyState())

    def finish_trip(self) -> None:
        print(f"[FreeState.finish_trip] Помилка: Водій {self.context.name} ще не на замовленні.")

    def go_offline(self) -> None:
        print(f"[FreeState.go_offline] Водій {self.context.name} йде на перерву. Перехід у статус 'Оффлайн'.")
        self.context.set_state(OfflineState())

    def go_online(self) -> None:
        print(f"[FreeState.go_online] Водій {self.context.name} вже на лінії та вільний.")


class BusyState(IDriverState):
    """Конкретний стан: Водій зайнятий (виконує замовлення)."""

    def accept_order(self, destination: str) -> None:
        print(f"[BusyState.accept_order] ВІДМОВА: Водій {self.context.name} зараз виконує інше замовлення.")

    def finish_trip(self) -> None:
        print(f"[BusyState.finish_trip] Водій {self.context.name} завершив поїздку. Перехід у статус 'Вільний'.")
        self.context.set_state(FreeState())

    def go_offline(self) -> None:
        print(f"[BusyState.go_offline] ВІДМОВА: Спочатку треба завершити поточну поїздку!")

    def go_online(self) -> None:
        print(f"[BusyState.go_online] Водій {self.context.name} вже на лінії, але зайнятий.")


class OfflineState(IDriverState):
    """Конкретний стан: Водій оффлайн (не працює / на перерві)."""

    def accept_order(self, destination: str) -> None:
        print(
            f"[OfflineState.accept_order] ВІДМОВА: Водій {self.context.name} зараз оффлайн і не може приймати замовлення.")

    def finish_trip(self) -> None:
        print(f"[OfflineState.finish_trip] Помилка: Водій {self.context.name} не на лінії.")

    def go_offline(self) -> None:
        print(f"[OfflineState.go_offline] Водій {self.context.name} вже оффлайн.")

    def go_online(self) -> None:
        print(f"[OfflineState.go_online] Водій {self.context.name} виходить на лінію. Перехід у статус 'Вільний'.")
        self.context.set_state(FreeState())


# ШАБЛОН: STRATEGY

class IPricingStrategy(ABC):
    """
    Інтерфейс Стратегії (Strategy).
    Визначає загальний метод для розрахунку вартості поїздки.
    """

    @abstractmethod
    def calculate_price(self, distance: float, time_minutes: float) -> float:
        """Обчислює та повертає вартість поїздки."""
        pass


class StandardPricingStrategy(IPricingStrategy):
    """Конкретна стратегія: Стандартний тариф."""

    def calculate_price(self, distance: float, time_minutes: float) -> float:
        price = (distance * 15.0) + (time_minutes * 2.0)
        print(f"[StandardPricingStrategy.calculate_price] Розрахунок за СТАНДАРТНИМ тарифом: {price:.2f} грн")
        return price


class SurgePricingStrategy(IPricingStrategy):
    """Конкретна стратегія: Високий попит (множник x1.5)."""

    def calculate_price(self, distance: float, time_minutes: float) -> float:
        base_price = (distance * 15.0) + (time_minutes * 2.0)
        surge_price = base_price * 1.5
        print(
            f"[SurgePricingStrategy.calculate_price] Розрахунок за тарифом ПІДВИЩЕНОГО ПОПИТУ: {surge_price:.2f} грн (додано х1.5)")
        return surge_price


class VipPricingStrategy(IPricingStrategy):
    """Конкретна стратегія: VIP тариф (фіксована подача + висока ціна кілометра)."""

    def calculate_price(self, distance: float, time_minutes: float) -> float:
        price = 150.0 + (distance * 35.0)  # 150 подача + 35 за км, час не враховуємо
        print(f"[VipPricingStrategy.calculate_price] Розрахунок за VIP тарифом: {price:.2f} грн (150 грн подача)")
        return price


class OrderPriceCalculator:
    """
    Контекст (Context) для стратегій розрахунку.
    Утримує посилання на конкретну стратегію і дозволяє її динамічно змінювати.
    """

    def __init__(self, strategy: IPricingStrategy) -> None:
        self._strategy = strategy
        print(f"[OrderPriceCalculator.__init__] Ініціалізація калькулятора зі стратегією: {type(strategy).__name__}")

    def set_strategy(self, strategy: IPricingStrategy) -> None:
        """Дозволяє замінити алгоритм розрахунку під час виконання."""
        print(f"[OrderPriceCalculator.set_strategy] Зміна стратегії на: {type(strategy).__name__}")
        self._strategy = strategy

    def get_trip_cost(self, distance: float, time_minutes: float) -> float:
        """Делегує обчислення вартості об'єкту поточної стратегії."""
        return self._strategy.calculate_price(distance, time_minutes)


# ДЕМОНСТРАЦІЯ ЛАБОРАТОРНОЇ №12
if __name__ == "__main__":
    print("Демонстрація State (Стан)")
    driver = DriverContext("Іван")

    # Спроба прийняти замовлення, будучи оффлайн
    print("\n[Крок 1]")
    driver.accept_order("Залізничний вокзал")

    # Вихід на лінію та прийняття замовлення
    print("\n[Крок 2]")
    driver.go_online()
    driver.accept_order("Залізничний вокзал")

    # Спроба прийняти ще одне замовлення в процесі
    print("\n[Крок 3]")
    driver.accept_order("Аеропорт")

    # Завершення поїздки і перехід на перерву
    print("\n[Крок 4]")
    driver.finish_trip()
    driver.go_offline()

    print("\nДемонстрація Strategy (Стратегія)")
    # Дистанція 10 км, час 20 хв
    dist = 10.0
    time_m = 20.0

    # Початковий розрахунок за стандартом
    calculator = OrderPriceCalculator(StandardPricingStrategy())
    cost1 = calculator.get_trip_cost(dist, time_m)

    # Пішов дощ, змінюємо стратегію на "Високий попит"
    print("")
    calculator.set_strategy(SurgePricingStrategy())
    cost2 = calculator.get_trip_cost(dist, time_m)

    # Клієнт вирішив замовити VIP авто
    print("")
    calculator.set_strategy(VipPricingStrategy())
    cost3 = calculator.get_trip_cost(dist, time_m)