class InsufficientFundsError(Exception):
    def __init__(self, available, required, code):
        msg = f"Недостаточно средств: доступно {available} {code}, " \
            f"требуется {required} {code}"
        super().__init__(msg)

class CurrencyNotFoundError(Exception):
    def __init__(self, code):
        msg = f"Неизвестная валюта: '{code}'"
        super().__init__(msg)

class ApiRequestError(Exception):
    def __init__(self, reason):
        msg = f"Ошибка при обращении к внешнему API: {reason}"
        super().__init__(msg)

class LogReadingError(Exception):
    def __init__(self, reason):
        msg = f"Ошибка чтения лога: {reason}"
        super().__init__(msg)