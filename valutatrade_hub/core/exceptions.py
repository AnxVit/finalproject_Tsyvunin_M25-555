class InsufficientFundsError(Exception):
    """The exception is a lack of funds in the wallet.
    """
    def __init__(self, available: float, required: float, code: str):
        """Initializing the exclusion of insufficient funds in the wallet
        Parameters:
        ------------
        available: float
            available amount of currency
        required: float
            required amount of currency
        code: str
            code of currency
        """
        if not isinstance(available, float) or not isinstance(required, float):
            raise TypeError("Неправильный тип кол-ва денег")
        if not isinstance(code, str):
            raise TypeError("Непправильный тип кода валюты")
        
        msg = f"Недостаточно средств: доступно {available} {code}, " \
            f"требуется {required} {code}"
        super().__init__(msg)

class CurrencyNotFoundError(Exception):
    """The exception is an unknown currency.
    """
    def __init__(self, code):
        """ Initializing the exclusion of an unknown currency
        Parameters:
        ------------
        code: str
            code of currency
        """
        if not isinstance(code, str):
            raise TypeError("Неправильный тип кода валюты")
        msg = f"Неизвестная валюта: '{code}'"
        super().__init__(msg)

class ApiRequestError(Exception):
    """The exception is an external error when accessing an external API.
    """
    def __init__(self, reason: str | Exception):
        """Initializing an external API error exception
        Parameters:
        ------------
        reason: str
            reason of error
        """
        if not isinstance(reason, (str, Exception)):
            raise TypeError("Неправильный тип причины ошибки")
        msg = f"Ошибка при обращении к внешнему API: {reason}"
        super().__init__(msg)

class LogReadingError(Exception):
    """The exception is an error reading from the log file.
    """
    def __init__(self, reason: str, file_path: str):
        """Initializing the error exception for reading a log file
        Parameters:
        ------------
        reason: str
            reason of error
        file_path: str
            log file path 
        """
        if not isinstance(reason, str):
            raise TypeError("Неправильный тип причины ошибки")
        if not isinstance(file_path, str):
            raise TypeError("Неправильный тип пути к файлу")
        
        msg = f"Ошибка чтения лога {file_path}: {reason} "
        super().__init__(msg)

class ConfigError(Exception):
    """The exception is an config error.
    """
    def __init__(self, reason: str, file_path: str):
        """Initializing the error exception for config
        Parameters:
        ------------
        reason: str
            reason of error
        file_path: str
            log file path 
        """
        if not isinstance(reason, str):
            raise TypeError("Неправильный тип причины ошибки")
        if not isinstance(file_path, str):
            raise TypeError("Неправильный тип пути к файлу")
        
        msg = f"Ошибка configa {file_path}: {reason} "
        super().__init__(msg)