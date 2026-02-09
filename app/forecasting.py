import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error

def preprocess_data(df):
    df = df.copy()
    date_col, sales_col = None, None

    for col in df.columns:
        if 'date' in col.lower() or 'time' in col.lower():
            date_col = col
        elif df[col].dtype in [np.float64, np.int64, np.float32, np.int32] and df[col].notnull().sum() > 10:
            sales_col = col

    if date_col is None or sales_col is None:
        raise ValueError("Could not detect appropriate 'Date' and 'Sales' columns.")

    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')

    if df[date_col].isnull().any():
        df[date_col] = pd.date_range(start=datetime.now() - timedelta(days=len(df)), periods=len(df))

    df = df[[date_col, sales_col]].rename(columns={date_col: 'Date', sales_col: 'Sales'})
    df = df.sort_values('Date')
    df['Sales'] = df['Sales'].fillna(method='ffill').fillna(method='bfill')
    df['Date'] = pd.to_datetime(df['Date'])
    df['Date'] = df['Date'].dt.to_period('M').astype(str)

    return df

def generate_forecast(data, periods=6):
    df = data.copy()
    df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m')
    df.set_index('Date', inplace=True)
    df = df.resample('M').sum().fillna(method='ffill')

    # Determine 80/20 split index
    split_index = int(len(df) * 0.8)
    train_data = df.iloc[:split_index]
    test_data = df.iloc[split_index:]

    # Fit model on training data
    model = ExponentialSmoothing(train_data, trend='add', seasonal='add', seasonal_periods=12).fit()

    # Forecast for testing period
    test_forecast = model.forecast(len(test_data))

    mae = mean_absolute_error(test_data, test_forecast)
    rmse = np.sqrt(mean_squared_error(test_data, test_forecast))

    future_forecast = model.forecast(periods)
    last_date = df.index[-1]
    future_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=periods, freq='M')

    forecast_df = pd.DataFrame({
        'Date': future_dates,
        'Forecast': future_forecast,
    })
    forecast_df['Lower_CI'] = forecast_df['Forecast'] - 1.96 * rmse
    forecast_df['Upper_CI'] = forecast_df['Forecast'] + 1.96 * rmse
    forecast_df[['Forecast', 'Lower_CI']] = forecast_df[['Forecast', 'Lower_CI']].clip(lower=0)

    df.index = df.index.to_period('M').astype(str)
    forecast_df['Date'] = forecast_df['Date'].dt.to_period('M').astype(str)

    return {
        'success': True,
        'historical_data': df.reset_index().rename(columns={'index': 'Date'}).to_dict(orient='records'),
        'forecast': forecast_df.to_dict(orient='records'),
        'metrics': {
            'mae': float(mae),
            'rmse': float(rmse),
            'accuracy': float(max(0, 100 - (mae / df['Sales'].mean() * 100)))
        }
    }
