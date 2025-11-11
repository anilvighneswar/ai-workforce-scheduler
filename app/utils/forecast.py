# Import necessary libraries
import pandas as pd
from prophet import Prophet

def load_data(file_path):
    """
    Load historical demand data from a CSV file.
    
    Parameters:
    - file_path: str, path to the CSV file
    
    Returns:
    - DataFrame containing the historical demand data
    """
    return pd.read_csv(file_path)

def prepare_data(df):
    """
    Prepare the data for forecasting by renaming columns and ensuring the correct format.
    
    Parameters:
    - df: DataFrame, historical demand data
    
    Returns:
    - DataFrame ready for Prophet model
    """
    df = df.rename(columns={'date': 'ds', 'demand': 'y'})
    df['ds'] = pd.to_datetime(df['ds'])
    return df

def forecast_demand(df, periods=30):
    """
    Forecast future demand using the Prophet model.
    
    Parameters:
    - df: DataFrame, prepared historical demand data
    - periods: int, number of days to forecast
    
    Returns:
    - DataFrame containing the forecasted demand
    """
    model = Prophet()
    model.fit(df)
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

def save_forecast(forecast, file_path):
    """
    Save the forecasted demand to a CSV file.
    
    Parameters:
    - forecast: DataFrame, forecasted demand data
    - file_path: str, path to save the CSV file
    """
    forecast.to_csv(file_path, index=False)