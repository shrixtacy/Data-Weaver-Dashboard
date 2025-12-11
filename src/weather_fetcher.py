"""
Weather Data Fetcher Module
Simulates fetching weather data from an API and returns structured DataFrame
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class WeatherFetcher:
    """Mock weather API client that generates realistic weather data"""
    
    def __init__(self):
        self.base_temp = 26.0  # Base temperature for Mumbai
        self.weather_conditions = ['Clear', 'Partly Cloudy', 'Cloudy', 'Rainy', 'Thunderstorm']
        
    def fetch_weather_data(self, start_date: str, end_date: str, city: str = "Mumbai") -> pd.DataFrame:
        """
        Simulate fetching weather data from API
        
        Args:
            start_date (str): Start date in YYYY-MM-DD format
            end_date (str): End date in YYYY-MM-DD format  
            city (str): City name (default: Mumbai)
            
        Returns:
            pd.DataFrame: Weather data with columns [date, temp, humidity, wind_speed, weather_main]
        """
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        dates = []
        temps = []
        humidity = []
        wind_speeds = []
        weather_mains = []
        
        current_date = start
        while current_date <= end:
            dates.append(current_date.strftime('%Y-%m-%d'))
            
            # Generate realistic temperature (20-35°C for Mumbai)
            temp_variation = random.uniform(-6, 8)
            temp = max(20, min(35, self.base_temp + temp_variation))
            temps.append(round(temp, 1))
            
            # Generate humidity (40-90%)
            humidity_val = random.randint(40, 90)
            humidity.append(humidity_val)
            
            # Generate wind speed (3-25 km/h)
            wind = round(random.uniform(3.0, 25.0), 1)
            wind_speeds.append(wind)
            
            # Generate weather condition (biased towards clear/cloudy)
            weather_weights = [0.3, 0.25, 0.2, 0.15, 0.1]  # Clear is most common
            weather_main = np.random.choice(self.weather_conditions, p=weather_weights)
            weather_mains.append(weather_main)
            
            current_date += timedelta(days=1)
        
        weather_df = pd.DataFrame({
            'date': dates,
            'temp': temps,
            'humidity': humidity,
            'wind_speed': wind_speeds,
            'weather_main': weather_mains
        })
        
        return weather_df
    
    def get_current_weather(self, city: str = "Mumbai") -> dict:
        """
        Get current weather for a city
        
        Args:
            city (str): City name
            
        Returns:
            dict: Current weather data
        """
        
        temp = round(random.uniform(20, 35), 1)
        humidity = random.randint(40, 90)
        wind_speed = round(random.uniform(3.0, 25.0), 1)
        weather_main = random.choice(self.weather_conditions)
        
        return {
            'city': city,
            'temperature': temp,
            'humidity': humidity,
            'wind_speed': wind_speed,
            'weather_condition': weather_main,
            'timestamp': datetime.now().isoformat()
        }

def load_sample_weather_data(file_path: str = "data/example_weather.csv") -> pd.DataFrame:
    """
    Load sample weather data from CSV file
    
    Args:
        file_path (str): Path to weather CSV file
        
    Returns:
        pd.DataFrame: Weather data
    """
    try:
        df = pd.read_csv(file_path)
        df['date'] = pd.to_datetime(df['date'])
        return df
    except FileNotFoundError:
        print(f"Weather data file not found at {file_path}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Example usage
    fetcher = WeatherFetcher()
    
    # Fetch weather data for date range
    weather_data = fetcher.fetch_weather_data('2024-11-01', '2024-11-30')
    print("Generated Weather Data:")
    print(weather_data.head())
    
    # Get current weather
    current = fetcher.get_current_weather()
    print(f"\nCurrent Weather: {current}")
    
    # Load sample data
    sample_data = load_sample_weather_data()
    print(f"\nSample Data Shape: {sample_data.shape}")