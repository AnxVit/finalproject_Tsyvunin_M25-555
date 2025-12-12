def parse_str_to_numeric(value: str) -> float:
    '''
    Parse float from str
    Parameters
    ----------
    value: any

    Returns
    -------
    float
    '''
    if not isinstance(value, str):
        raise TypeError("Неправильный тип парсинга. Ожидается str")
    try:
        float_val = float(value)
        return float_val
    except (ValueError, TypeError):
        raise ValueError(f"Неправльный тип: {type(value)}. Ожидается float")

def parse_str_to_int(value: str) -> int:
    '''
    Parse int from str
    Parameters
    ----------
    value: any

    Returns
    -------
    int
    '''
    if not isinstance(value, str):
        raise TypeError("Неправильный тип парсинга. Ожидается str")
    try:
        int_val = int(value)
        return int_val
    except (ValueError, TypeError):
        raise ValueError(f"Неправльный тип: {type(value)}. Ожидается int")