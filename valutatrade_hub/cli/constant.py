REGISETER_COMMAND = "register"
LOGIN_COMMAND = "login"
SHOW_PORTFOLIO_COMMAD = "show-portfolio"
BUY_COMMAND = "buy"
SELL_COMMAND = "sell"
GET_RATE_COMMAND = "get-rate"
UPDATE_RATE_COMMAND = "update-rates"
SHOW_RATES_COMMAND = "show-rates"
EXIT_COMMAND = "exit"
HELP_COMMAND = "help"

USER_KEY = "user_data"
PORTFOLIO_KEY = "portfolio_data"
RATE_KEY = "rate_data"
EXCHANGE_RATE_DATA = "exchange_rate_data"

COMMANDS = {
    "register --username <str> --password <str>": "регистрация пользователя",
    "login --username <str> --password <str>": "вход в аккаунт пользователя",
    "show-portfolio (--base <str>)":"показать портфолио пользователя",
    "buy --currency <str> --amount <float>": "купить валюту",
    "sell --currency <str> --amount <float>": "продать валюту",
    "get-rate --from <str> --to <str>": "получить курс валюты",
    "update-rates (--source <str>)": "обновить курс валют",
    "show-rates (--top <int> | --currency <str>)": "список актуальных курсов из кэша",
    "quit": "выход",
    "help": "посмотерть команды"
}