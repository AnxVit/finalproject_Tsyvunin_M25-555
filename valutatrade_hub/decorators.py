import json
import os
from datetime import datetime
from functools import wraps
from pathlib import Path

import valutatrade_hub.logging_config as conf
from valutatrade_hub.core.exceptions import ApiRequestError


def log_parser(func):
    """Log parser decorator
    Save and/or print logs 
    Format:
        - JSON
        - TEXT
    LogLevel:
        - INFO
        - DEBUG
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        log = LogBuilder(
            files_path=conf.LOG_DIR,
            file_name=conf.LOG_PARSER_FILE,
            format=conf.FORMAT,
            ext=conf.LOG_EXT
        )
        log.function(func)
        try:
            res = func(*args, **kwargs)
            log.timestamp()
            log.result("OK")
            log.full_log()
            log.save_log()
            return res
        except ApiRequestError as e:
            log.error_msg(e)
            log.full_log()
            log.save_log()
            raise e
    return wrapper

def log_action(func):
    """Log action decorator
    Save and/or print logs 
    Format:
        - JSON
        - TEXT
    LogLevel:
        - INFO
        - DEBUG
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        log = LogBuilder(
            files_path=conf.LOG_DIR,
            file_name=conf.LOG_ACTION_FILE,
            level=conf.LEVEL,
            format=conf.FORMAT,
            ext=conf.LOG_EXT
        )
        log.function(func)
        log.currency(kwargs.get("currency", None))
        log.amount(kwargs.get("amount", None))
        user = getattr(self, '_user')
        log.user(user)
        try:
            rate = func(self, *args, **kwargs)
            log.timestamp()
            log.rate(rate)
            log.base("USD")
            log.result("OK")
            log.full_log()
            log.save_log()
        except Exception as e:
            log.timestamp()
            log.result("ERROR")
            log.error_msg(e)
            log.full_log()
            log.save_log()
            raise e
    return wrapper


class LogBuilder:
    """ Log builder class
    """
    def __init__(self, 
                files_path: str,
                file_name: str,
                level: str = "INFO", 
                format: str = "TEXT",
                ext: str = ".log"):
        self.format = format
        self._file_name = file_name
        self.level = level
        self._files_path = files_path
        self._ext = ext
        match format:
            case "TEXT":
                self.log_msg = ""
            case "JSON":
                self.log_msg = {}
            case _:
                raise ValueError("Неизвестный формат")

    def function(self, func):
        match self.format:
            case "TEXT":
                self.log_msg += func.__name__.upper() + " "
            case "JSON":
                self.log_msg["FUNC"] = func.__name__.upper() + " "
            case _:
                raise ValueError("Неизвестный формат")


    def user(self, user):
        if user is not None:
            match self.format:
                case "TEXT":
                    self.log_msg += f"user='{user.username}' "
                case "JSON":
                    self.log_msg["user"] = user.username
                case _:
                    raise ValueError("Неизвестный формат")
    
    def currency(self, currency):
        if currency is not None:
            match self.format:
                case "TEXT":
                    self.log_msg += f"currency={currency} "
                case "JSON":
                    self.log_msg["currency"] = currency
                case _:
                    raise ValueError("Неизвестный формат")
    
    def amount(self, amount):
        if amount is not None:
            match self.format:
                case "TEXT":
                    self.log_msg += f"amount={amount} "
                case "JSON":
                    self.log_msg["amount"] = amount
                case _:
                    raise ValueError("Неизвестный формат")

    def rate(self, rate):
        match self.format:
            case "TEXT":
                self.log_msg += f"rate={rate} "
            case "JSON":
                self.log_msg["rate"] = rate
            case _:
                raise ValueError("Неизвестный формат")

    def base(self, base):
        match self.format:
            case "TEXT":
                self.log_msg += f"base={base} "
            case "JSON":
                self.log_msg["base"] = base
            case _:
                raise ValueError("Неизвестный формат")

    def result(self, result):
        match self.format:
            case "TEXT":
                self.log_msg += f"result={result} "
            case "JSON":
                self.log_msg["result"] = result
            case _:
                raise ValueError("Неизвестный формат")

    def error_msg(self, msg):
        match self.format:
            case "TEXT":
                self.log_msg += f"error_message={msg} "
            case "JSON":
                self.log_msg["error_message"] = msg
            case _:
                raise ValueError("Неизвестный формат")

    def timestamp(self):
        match self.format:
            case "TEXT":
                self.log_msg = datetime.now().isoformat() + " " + self.log_msg
            case "JSON":
                self.log_msg["TIMESTAMP"] = datetime.now().isoformat()
            case _:
                raise ValueError("Неизвестный формат")

    def full_log(self):
        """Concat full log
        """
        match self.format:
            case "TEXT":
                self.log_msg = self.level + " " + self.log_msg
            case "JSON":
                self.log_msg = self.log_msg["LEVEL"] = self.level
            case _:
                raise ValueError("Неизвестный формат")
            
    def save_log(self):
        """Save log to file and/or print
        """
        filename = self._filename()

        if self.level == "DEBUG":
            print(self.log_msg)

        with open(self._files_path + filename, "a", encoding="utf-8") as f:
            match self.format:
                case "TEXT":
                    f.write(self.log_msg + "\n")
                case "JSON":
                    json.dump(self.log_msg, f, ensure_ascii=False)
                case _:
                    raise ValueError("Неизвестный формат")
                
    def _filename(self):
        """Get filename
        If file is overwritting: next filename
        """
        filename = self._file_name + self._ext
        if not os.path.isdir(self._files_path):
            os.mkdir(self._files_path)
            return filename
        number = 0
        log_dir = Path(self._files_path)
        log_files = sorted(
            log_dir.glob(f"*{self._ext}"), 
            key=os.path.getmtime, 
            reverse=True
        )
        if log_files:
            latest_log = log_files[0]
            name = latest_log.name.split(".")[0]
            list_name = name.split('_', maxsplit=2)
            if len(list_name) == 2:
                number = int(list_name[1])
            
            size_bytes = latest_log.stat().st_size
            if size_bytes > conf.MAX_SIZE:
                filename = self._file_name + "_" + str(number + 1) + self._ext
                with open(self._files_path + filename, "w", encoding="utf-8"):
                    pass
            else:
                filename = self._file_name + "_" + str(number) + self._ext
        else:
            with open(self._files_path + filename, "w", encoding="utf-8"):
                pass
        return filename