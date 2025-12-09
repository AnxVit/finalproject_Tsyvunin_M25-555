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
