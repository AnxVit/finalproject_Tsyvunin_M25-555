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
        float_val = float(value)
        return float_val
    except (ValueError, TypeError):
        raise ValueError(f"Неправльный тип: {type(value)}. Ожидается float")

def parse_str_to_int(value):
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
        int_val = int(value)
        return int_val
    except (ValueError, TypeError):
        raise ValueError(f"Неправльный тип: {type(value)}. Ожидается int")