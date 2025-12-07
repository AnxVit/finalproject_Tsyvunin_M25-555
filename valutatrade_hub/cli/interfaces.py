import shlex

import prompt

import valutatrade_hub.cli.constant as const
import valutatrade_hub.core.usecases as usecases


def main_loop():
    user = None
    while True:
        user_input = enter_command()
        args = shlex.split(user_input)
        command = args[0]

        try:
            match command:
                case const.REGISETER_COMMAND:
                    usecases.handle_register(args)
                case const.LOGIN_COMMAND:
                    user = usecases.handle_login(args)
                case const.SHOW_PORTFOLIO_COMMAD:      
                    usecases.handle_show_portfolio(args, user)
                case const.BUY_COMMAND:
                    usecases.handle_buy(args, user)
                case const.SELL_COMMAND:
                    usecases.handle_sell(args, user)
                case const.GET_RATE_COMMAND:
                    usecases.handle_get_rate(args)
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