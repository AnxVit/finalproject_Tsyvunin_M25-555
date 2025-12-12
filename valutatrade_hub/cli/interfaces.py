import shlex

import prompt

import valutatrade_hub.cli.constant as const
import valutatrade_hub.core.currencies as currencies
import valutatrade_hub.core.exceptions as excep
from valutatrade_hub.core.usecases import UseCases
from valutatrade_hub.infra.database import PortfolioDatabase, RateDatabase, UserDatabase
from valutatrade_hub.infra.settings import SettingsLoader
from valutatrade_hub.parser_service.api_clients import (
    CoinGeckoClient,
    ExchangeRateApiClient,
)
from valutatrade_hub.parser_service.config import CurrencyConfig, ParserConfig
from valutatrade_hub.parser_service.storage import ExchangeRateDatabase
from valutatrade_hub.parser_service.updater import RatesUpdater


class App:
    """The main program launch class
    """
    def __init__(self):
        """Program initialization
        Creating the necessary entities
        """
        settings = SettingsLoader()
        user_repo = UserDatabase(settings.get(const.USER_KEY))
        portfolio_repo = PortfolioDatabase(
            settings.get(const.PORTFOLIO_KEY)
        )
        rate_repo = RateDatabase(settings.get(const.RATE_KEY))

        config = ParserConfig()
        self._init_currencies(config.currency)
        coin_gecko_client = CoinGeckoClient(config)
        exchange_rate_api_client = ExchangeRateApiClient(config)

        exchange_rate_database = ExchangeRateDatabase(
            settings.get(const.EXCHANGE_RATE_DATA), settings.get(const.RATE_KEY)
        )
        clients = [coin_gecko_client, exchange_rate_api_client]

        updater = RatesUpdater(clients, exchange_rate_database)

        self._usecases = UseCases(
            settings, 
            user_repo, 
            portfolio_repo, 
            rate_repo, 
            updater,
            config.currency.BASE_CURRENCY
        )

    def _init_currencies(self, config: CurrencyConfig) -> None:
        """ Currencies inizialization
        Parameters
        ----------
        config: CurrencyConfig
            currency config
        Returns
        -------
        None 
        """
        if not isinstance(config, CurrencyConfig):
            raise TypeError("Неправильный тип конфига валют")
        
        for code, name in config.CRYPTO_ID_MAP.items():
            currencies.init_currecny(currencies.CryptoCurrency(name, code, "", 0.0))
        
        for code, name in config.FIAT_ID_MAP.items():
            currencies.init_currecny(currencies.FiatCurrency(name, code, ""))

    def main_loop(self):
        """ The main cycle of the program
        """
        self.show_help(const.COMMANDS)
        while True:
            user_input = self._enter_command()
            args = shlex.split(user_input)
            command = args[0]
            try:
                match command:
                    case const.REGISETER_COMMAND:
                        self._usecases.handle_register(args)
                    case const.LOGIN_COMMAND:
                        self._usecases.handle_login(args)
                    case const.SHOW_PORTFOLIO_COMMAD:      
                        self._usecases.handle_show_portfolio(args)
                    case const.BUY_COMMAND:
                        self._usecases.handle_buy(args)
                    case const.SELL_COMMAND:
                        self._usecases.handle_sell(args)
                    case const.GET_RATE_COMMAND:
                        self._usecases.handle_get_rate(args)
                    case const.UPDATE_RATE_COMMAND:
                        self._usecases.handle_update_rates(args)
                    case const.SHOW_RATES_COMMAND:
                        self._usecases.handle_show_rates(args)
                    case const.EXIT_COMMAND:
                        return
                    case const.HELP_COMMAND:
                        self.show_help(const.COMMANDS)
                    case _:
                        print(f"Функции {command} нет. Попробуйте снова.")
            except (ValueError, TypeError) as e:
                print(f"Ошибка пользователя: {e}")
            except (excep.ApiRequestError, 
                    excep.CurrencyNotFoundError, 
                    excep.InsufficientFundsError) as e:
                print(e)
            except excep.LogReadingError as e:
                print(f"Возникли проблемы с чтением из лога: {e}")
            except Exception as e:
                print(f"Неожиданная ошибка: {e}")


    def _enter_command(self):
        '''
        Entering the user's command
        Parameters
        ----------
        None

        Returns
        -------
        str
            user's command
        '''
        command = prompt.string('Введите команду: ')
        print()
        return command
    
    def show_help(self, COMMANDS):
        '''
        Show acceptable commands

        Parameters
        ----------
        COMMANDS: dict
            command -> description

        Returns
        -------
        None
        '''
        print("\nДоступные команды:")
        for command, description in COMMANDS.items():
            print(f"{command:<16} - {description}")