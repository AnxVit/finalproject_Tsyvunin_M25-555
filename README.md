# finalproject_Tsyvunin_M25-555
## Описание

**ValutaTrade Hub**

Платформа для отслеживания и симуляции торговли валютами

Это комплексная платформа, которая позволяет пользователям регистрироваться, управлять своим виртуальным портфелем фиатных и криптовалют, совершать сделки по покупке/продаже, а также отслеживать актуальные курсы в реальном времени. Система состоит из двух основных сервисов:

- Сервис Парсинга (Parser Service): Отдельное приложение, которое по запросу или расписанию обращается к публичным API, получает актуальные курсы, сравнивает их с предыдущими значениями и сохраняет историю в базу данных.
- Основной Сервис (Core Service): Главное приложение, которое предоставляет пользовательский интерфейс (CLI), управляет пользователями, их кошельками, историей транзакций и взаимодействует с сервисом парсинга для получения актуальных курсов.
## Структура проекта
```
finalproject_<фамилия>_<группа>/
│  
├── data/
│    ├── users.json          
│    ├── portfolios.json       
│    ├── rates.json               
│    └── exchange_rates.json   
├── valutatrade_hub/
│    ├── __init__.py
│    ├── logging_config.py         
│    ├── decorators.py            
│    ├── core/
│    │    ├── __init__.py
│    │    ├── currencies.py         
│    │    ├── exceptions.py         
│    │    ├── models.py           
│    │    ├── usecases.py          
│    │    └── utils.py             
│    ├── infra/
│    │    ├─ __init__.py
│    │    ├── settings.py           
│    │    └── database.py          
│    ├── parser_service/
│    │    ├── __init__.py
│    │    ├── config.py             
│    │    ├── api_clients.py        
│    │    ├── updater.py           
│    │    └── storage.py          
│    └── cli/
│         ├─ __init__.py
│         ├─ interface.py
│         └─ constant.py
│
├── main.py
├── Makefile
├── poetry.lock
├── pyproject.toml
├── README.md
├── config.json
└── .gitignore
```
## Команды работы перед запуском программы
```
install: установка зависимостей / настройка окружения

project: запуск программы

build: сборка Python-пакета в дистрибутивные форматы

publish: проверка публикации

package-install: установка пакетов

lint: линтер проверки качества кода
```

## Команды при работе с командой
Регистрация:
```
register --username <str> --password <str>
```

Логин:
```
login --username <str> --password <str>
```

Показать портфолио
```
show-portfolio (--base <str>)
```

Купить валюту:
```
buy --currency <str> --amount <float>
```

Продать валюту:
```
sell --currency <str> --amount <float>
```

Получение курса:
```
get-rate --from <str> --to <str>
```

Обновить курс валют
```
update-rates (--source <str>)
```

Список актуальных курсов из локального кеша с возможностью фильтрации.
```
show-rates (--top <int> | --currency <str>)
```

## Database
В `config.json` задаются пути к файлам хранения данных и время жизни кэша
```
{
    "user_data": "./data/users.json",
    "portfolio_data": "./data/portfolios.json",
    "rate_data": "./data/rates.json",
    "exchange_rate_data": "./data/exchange_rates.json",

    "rate_ttl": 30000
}
```

### Кэш
В `rate_ttl` указывается время жизни курса валют
По истечению этого срока, данные обновляются при следующем запросе

## Parser
В `valutetrade_hub/parser_service/config.py` задана конфигурация сервиса парсинга.

Если необходимо нужно поменять данные.
### Ключ
Для работы с сервисом ExchangeRate-API необходимо:
1. Перейдите на сайт https://www.exchangerate-api.com/.
2. Зарегистрируйтесь — это бесплатно.
3. После регистрации вы получите персональный API-ключ
4. Добавить ключ в переменные окружения:
```
export EXCHANGERATE_API_KEY=<api-key>
```

## Пример работы
[![asciicast](https://asciinema.org/a/Aibhh5xNpo4Fv48XQqmF9sFG0)](https://asciinema.org/a/Aibhh5xNpo4Fv48XQqmF9sFG0)