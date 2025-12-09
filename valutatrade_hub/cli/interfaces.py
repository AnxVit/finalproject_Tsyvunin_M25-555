import shlex

import prompt

import valutatrade_hub.cli.constant as const
import valutatrade_hub.core.usecases as usecases
from valutatrade_hub.infra.database import PortfolioDatabase, RateDatabase, UserDatabase
from valutatrade_hub.infra.settings import SettingsLoader


def main_loop():
    user = None
    settings = SettingsLoader()
    user_repo = UserDatabase(settings.get(const.USER_KEY))
    portfolio_repo = PortfolioDatabase(settings.get(const.PORTFOLIO_KEY))
    rate_repo = RateDatabase(settings.get(const.RATE_KEY))
    while True:
        user_input = enter_command()
        args = shlex.split(user_input)
        command = args[0]

        try:
            match command:
                case const.REGISETER_COMMAND:
                    usecases.handle_register(args, user_repo, portfolio_repo)
                case const.LOGIN_COMMAND:
                    user = usecases.handle_login(args, user_repo)
                case const.SHOW_PORTFOLIO_COMMAD:      
                    usecases.handle_show_portfolio(args, user, portfolio_repo )
                case const.BUY_COMMAND:
                    usecases.handle_buy(args, user, portfolio_repo)
                case const.SELL_COMMAND:
                    usecases.handle_sell(args, user, portfolio_repo)
                case const.GET_RATE_COMMAND:
                    usecases.handle_get_rate(args, rate_repo, settings)
                case _:
                    print(f"Функции {command} нет. Попробуйте снова.")
        except (ValueError, TypeError) as e:
            print(e)
        except Exception as e:
            print("Неожиданная ошибка: ", e)


def enter_command():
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