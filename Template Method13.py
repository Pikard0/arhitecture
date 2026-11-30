"""
БЛОК 4. ПОВЕДІНКОВІ ШАБЛОНИ. Лабораторна робота №13.
Предметна область: Служба таксі.
Шаблони: Template Method (Шаблонний метод), Visitor (Відвідувач).
"""
from abc import ABC, abstractmethod


# ШАБЛОН: TEMPLATE METHOD

class SystemReportTemplate(ABC):
    """
    Абстрактний базовий клас, що задає Шаблонний метод (Template Method).
    Визначає скелет алгоритму формування системного звіту.
    """

    def generate_report(self) -> None:
        """
        Шаблонний метод. Задає жорстку послідовність кроків алгоритму.
        Дочірні класи не можуть змінити цей порядок.
        """
        print(f"\n[SystemReportTemplate.generate_report] === Початок генерації звіту: {self.__class__.__name__} ===")
        self._collect_data()
        self._format_header()
        self._format_body()  # Цей крок реалізують дочірні класи
        self._format_footer()
        self._export_report()
        print("[SystemReportTemplate.generate_report] === Звіт успішно згенеровано ===\n")

    def _collect_data(self) -> None:
        """Спільний крок: збір даних з бази."""
        print("[SystemReportTemplate._collect_data] Підключення до БД та збір базових даних...")

    def _format_header(self) -> None:
        """Спільний крок: формування заголовка."""
        print("[SystemReportTemplate._format_header] Додавання стандартного логотипу та заголовка таксопарку.")

    @abstractmethod
    def _format_body(self) -> None:
        """
        Абстрактний крок. Кожен тип звіту формує основну частину по-своєму.
        Повинен бути перевизначений у дочірніх класах.
        """
        pass

    def _format_footer(self) -> None:
        """Спільний крок: формування підвалу звіту."""
        print("[SystemReportTemplate._format_footer] Додавання підпису менеджера та дати генерації.")

    def _export_report(self) -> None:
        """Спільний крок: експорт звіту (hook - може бути перевизначений, але має базову реалізацію)."""
        print("[SystemReportTemplate._export_report] Збереження звіту у форматі PDF за замовчуванням.")


class FinancialReport(SystemReportTemplate):
    """Конкретна реалізація звіту: Фінансовий звіт компанії."""

    def _format_body(self) -> None:
        print("[FinancialReport._format_body] Аналіз транзакцій, розрахунок прибутку та комісій платіжних систем.")
        print(" -> Вивід таблиці доходів за місяць.")

    def _export_report(self) -> None:
        """Перевизначення кроку експорту (Hook) для фінансового звіту."""
        print("[FinancialReport._export_report] Експорт фінансового звіту у безпечний формат Excel (XLSX).")


class DriverPerformanceReport(SystemReportTemplate):
    """Конкретна реалізація звіту: Звіт про ефективність водіїв."""

    def _format_body(self) -> None:
        print("[DriverPerformanceReport._format_body] Підрахунок виконаних замовлень, середнього рейтингу та скарг.")
        print(" -> Вивід рейтингової таблиці водіїв (ТОП-10).")

# ШАБЛОН: VISITOR


class ITaxiSystemVisitor(ABC):
    """
    Інтерфейс Відвідувача (Visitor).
    Оголошує набір методів відвідування для кожного конкретного типу
    елемента системи (Клієнт, Водій, Авто).
    """

    @abstractmethod
    def visit_client(self, element: 'ClientElement') -> None:
        pass

    @abstractmethod
    def visit_driver(self, element: 'DriverElement') -> None:
        pass

    @abstractmethod
    def visit_vehicle(self, element: 'VehicleElement') -> None:
        pass


class ITaxiElement(ABC):
    """
    Інтерфейс Елемента (Element).
    Оголошує метод accept, який приймає Відвідувача.
    """

    @abstractmethod
    def accept(self, visitor: ITaxiSystemVisitor) -> None:
        pass


class ClientElement(ITaxiElement):
    """Конкретний елемент: Клієнт."""

    def __init__(self, name: str, trips_count: int):
        self.name = name
        self.trips_count = trips_count

    def accept(self, visitor: ITaxiSystemVisitor) -> None:
        """Подвійна диспетчеризація: викликаємо метод відвідувача для клієнта."""
        visitor.visit_client(self)


class DriverElement(ITaxiElement):
    """Конкретний елемент: Водій."""

    def __init__(self, name: str, rating: float):
        self.name = name
        self.rating = rating

    def accept(self, visitor: ITaxiSystemVisitor) -> None:
        visitor.visit_driver(self)


class VehicleElement(ITaxiElement):
    """Конкретний елемент: Автомобіль."""

    def __init__(self, model: str, mileage: float):
        self.model = model
        self.mileage = mileage

    def accept(self, visitor: ITaxiSystemVisitor) -> None:
        visitor.visit_vehicle(self)


class ExportDataVisitor(ITaxiSystemVisitor):
    """
    Конкретний відвідувач: Експорт даних.
    Збирає дані з різних елементів і "експортує" їх (наприклад, для API).
    """

    def visit_client(self, element: ClientElement) -> None:
        print(f"[ExportDataVisitor] JSON Експорт Клієнта: {{'name': '{element.name}', 'trips': {element.trips_count}}}")

    def visit_driver(self, element: DriverElement) -> None:
        print(
            f"[ExportDataVisitor] JSON Експорт Водія: {{'driver_name': '{element.name}', 'rating': {element.rating}}}")

    def visit_vehicle(self, element: VehicleElement) -> None:
        print(
            f"[ExportDataVisitor] JSON Експорт Авто: {{'car_model': '{element.model}', 'mileage_km': {element.mileage}}}")


class AuditNotificationVisitor(ITaxiSystemVisitor):
    """
    Конкретний відвідувач: Аудит та сповіщення.
    Виконує специфічні перевірки елементів і надсилає їм повідомлення залежно від їхнього стану.
    """

    def visit_client(self, element: ClientElement) -> None:
        if element.trips_count > 10:
            print(f"[AuditNotificationVisitor] Клієнту '{element.name}' відправлено VIP промокод (більше 10 поїздок).")
        else:
            print(f"[AuditNotificationVisitor] Клієнту '{element.name}' відправлено стандартне привітання.")

    def visit_driver(self, element: DriverElement) -> None:
        if element.rating < 4.0:
            print(
                f"[AuditNotificationVisitor] УВАГА: Водій '{element.name}' має низький рейтинг ({element.rating}). Запросити на переатестацію.")
        else:
            print(
                f"[AuditNotificationVisitor] Водій '{element.name}' має відмінний рейтинг ({element.rating}). Нарахувати бонус.")

    def visit_vehicle(self, element: VehicleElement) -> None:
        if element.mileage > 15000:
            print(
                f"[AuditNotificationVisitor] АВТО '{element.model}' потребує технічного обслуговування (пробіг {element.mileage} км).")
        else:
            print(f"[AuditNotificationVisitor] АВТО '{element.model}' у нормі.")



# ДЕМОНСТРАЦІЯ ЛАБОРАТОРНОЇ №13

if __name__ == "__main__":
    print("=== Демонстрація Template Method (Шаблонний метод) ===")

    finance_report = FinancialReport()
    finance_report.generate_report()

    driver_report = DriverPerformanceReport()
    driver_report.generate_report()

    print(" Демонстрація Visitor (Відвідувач) ")

    # Створюємо масив елементів системи
    elements: list[ITaxiElement] = [
        ClientElement("Андрій", 12),
        ClientElement("Марія", 3),
        DriverElement("Олег", 4.8),
        DriverElement("Іван", 3.7),
        VehicleElement("Renault Logan", 16000.0),
        VehicleElement("Nissan Leaf", 5000.0)
    ]

    # Відвідувач 1: Експорт даних
    print("\n[Операція 1: Експорт даних у JSON]")
    exporter = ExportDataVisitor()
    for el in elements:
        el.accept(exporter)

    # Відвідувач 2: Аудит та сповіщення
    print("\n[Операція 2: Системний аудит та розсилка повідомлень]")
    auditor = AuditNotificationVisitor()
    for el in elements:
        el.accept(auditor)