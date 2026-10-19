"""
Модуль сервісів інфраструктури.
"""
from interfaces import INotifier

class SmsNotifier(INotifier):
    """
    Конкретна реалізація INotifier.
    Завдяки DIP контролер не знатиме про цей клас, а працюватиме через абстракцію.
    """
    def notify(self, phone: str, message: str) -> None:
        print(f"[SmsNotifier.notify] SMS на {phone}: {message}")

class PushNotifier(INotifier):
    """Альтернативна реалізація сповіщень."""
    def notify(self, phone: str, message: str) -> None:
        print(f"[PushNotifier.notify] Push-сповіщення клієнту (телефон {phone}): {message}")