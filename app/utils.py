import pandas as pd

def datetimeformat(value, format='%b-%Y'):
    try:
        return pd.to_datetime(value).strftime(format)
    except:
        return value
