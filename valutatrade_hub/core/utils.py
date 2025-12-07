import json

import valutatrade_hub.core.constant as const


def load_users():
    with open(const.DATA_USERS, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data
    
def save_users(users):
    with open(const.DATA_USERS, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4)

def load_portfolio():
    with open(const.DATA_PORTFOLIOS, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data
    
def save_porfolio(portfolio):
     with open(const.DATA_PORTFOLIOS, "w", encoding="utf-8") as f:
        json.dump(portfolio, f, indent=4)

def load_rates():
    with open(const.DATA_PORTFOLIOS, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data
    
def save_rates(rates):
     with open(const.DATA_RATES, "w", encoding="utf-8") as f:
        json.dump(rates, f, indent=4)

def parse_str_to_numeric(value):
    '''
    Parse float from str
    Parameters
    ----------
    value: any
    Returns
    -------
    float
    '''
    try:
        int_val = float(value)
        return int_val
    except (ValueError, TypeError):
        raise ValueError("Неправльный тип amount")
