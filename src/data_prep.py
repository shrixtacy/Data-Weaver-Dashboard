"""
Data Preparation Module
Handles loading, cleaning, and merging of order and weather datasets
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

class DataPreprocessor:
    """Handles all data preprocessing operations"""
    
    def __init__(self):
        self.orders_df = None
        self.weather_df = None
        self.merged_df = None
        
    def load_orders_data(self, file_path: str = "data/sample_orders.csv") -> pd.DataFrame:
        """
        Load and preprocess orders data
        
        Args:
            file_path (str): Path to orders CSV file
            
        Returns:
            pd.DataFrame: Processed orders data
        """
        try:
            df = pd.read_csv(file_path)
            
            # Convert order_time to datetime
            df['order_time'] = pd.to_datetime(df['order_time'])
            
            # Extract date for merging
            df['date'] = df['order_time'].dt.date
            
            # Add hour for time-based analysis
            df['hour'] = df['order_time'].dt.hour
            
            # Add day of week
            df['day_of_week'] = df['order_time'].dt.day_name()
            
            self.orders_df = df
            print(f"Loaded {len(df)} orders from {file_path}")
            return df
            
        except FileNotFoundError:
            print(f"Orders file not found at {file_path}")
            return pd.DataFrame()
    
    def load_weather_data(self, file_path: str = "data/example_weather.csv") -> pd.DataFrame:
        """
        Load and preprocess weather data
        
        Args:
            file_path (str): Path to weather CSV file
            
        Returns:
            pd.DataFrame: Processed weather data
        """
        try:
            df = pd.read_csv(file_path)
            
            # Convert date to datetime
            df['date'] = pd.to_datetime(df['date']).dt.date
            
            # Add temperature categories
            df['temp_category'] = pd.cut(df['temp'], 
                                       bins=[0, 20, 25, 30, 40], 
                                       labels=['Cold', 'Cool', 'Warm', 'Hot'])
            
            # Add weather severity score
            weather_severity = {
                'Clear': 1,
                'Partly Cloudy': 2,
                'Cloudy': 3,
                'Rainy': 4,
                'Thunderstorm': 5
            }
            df['weather_severity'] = df['weather_main'].map(weather_severity)
            
            self.weather_df = df
            print(f"Loaded {len(df)} weather records from {file_path}")
            return df
            
        except FileNotFoundError:
            print(f"Weather file not found at {file_path}")
            return pd.DataFrame()
    
    def aggregate_daily_orders(self) -> pd.DataFrame:
        """
        Aggregate orders by date for merging with weather data
        
        Returns:
            pd.DataFrame: Daily aggregated order statistics
        """
        if self.orders_df is None:
            print("Orders data not loaded. Call load_orders_data() first.")
            return pd.DataFrame()
        
        daily_stats = self.orders_df.groupby('date').agg({
            'order_id': 'count',
            'order_value': ['sum', 'mean', 'std'],
            'restaurant_id': 'nunique'
        }).round(2)
        
        # Flatten column names
        daily_stats.columns = [
            'total_orders',
            'total_revenue', 
            'avg_order_value',
            'order_value_std',
            'unique_restaurants'
        ]
        
        # Reset index to make date a column
        daily_stats = daily_stats.reset_index()
        
        return daily_stats
    
    def merge_datasets(self) -> pd.DataFrame:
        """
        Merge daily order statistics with weather data
        
        Returns:
            pd.DataFrame: Merged dataset ready for analysis
        """
        if self.orders_df is None or self.weather_df is None:
            print("Both datasets must be loaded first.")
            return pd.DataFrame()
        
        # Get daily order aggregations
        daily_orders = self.aggregate_daily_orders()
        
        # Merge on date
        merged = pd.merge(daily_orders, self.weather_df, on='date', how='inner')
        
        # Add derived features
        merged['revenue_per_restaurant'] = merged['total_revenue'] / merged['unique_restaurants']
        merged['orders_per_restaurant'] = merged['total_orders'] / merged['unique_restaurants']
        
        # Add weather impact indicators
        merged['is_rainy'] = merged['weather_main'].isin(['Rainy', 'Thunderstorm'])
        merged['is_hot'] = merged['temp'] > 30
        merged['is_humid'] = merged['humidity'] > 75
        
        self.merged_df = merged
        print(f"Successfully merged datasets. Final shape: {merged.shape}")
        return merged
    
    def get_summary_stats(self) -> dict:
        """
        Generate summary statistics for the merged dataset
        
        Returns:
            dict: Summary statistics
        """
        if self.merged_df is None:
            return {}
        
        df = self.merged_df
        
        stats = {
            'total_days': len(df),
            'total_orders': df['total_orders'].sum(),
            'total_revenue': df['total_revenue'].sum(),
            'avg_daily_orders': df['total_orders'].mean(),
            'avg_daily_revenue': df['total_revenue'].mean(),
            'avg_temperature': df['temp'].mean(),
            'rainy_days': df['is_rainy'].sum(),
            'hot_days': df['is_hot'].sum(),
            'correlation_temp_orders': df['temp'].corr(df['total_orders']),
            'correlation_temp_revenue': df['temp'].corr(df['total_revenue'])
        }
        
        return stats
    
    def export_merged_data(self, file_path: str = "data/merged_data.csv"):
        """
        Export merged dataset to CSV
        
        Args:
            file_path (str): Output file path
        """
        if self.merged_df is not None:
            self.merged_df.to_csv(file_path, index=False)
            print(f"Merged data exported to {file_path}")
        else:
            print("No merged data to export. Run merge_datasets() first.")

def main():
    """Main function to demonstrate data preprocessing pipeline"""
    
    # Initialize preprocessor
    processor = DataPreprocessor()
    
    # Load datasets
    orders = processor.load_orders_data()
    weather = processor.load_weather_data()
    
    if not orders.empty and not weather.empty:
        # Merge datasets
        merged = processor.merge_datasets()
        
        # Print summary statistics
        stats = processor.get_summary_stats()
        print("\n=== SUMMARY STATISTICS ===")
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"{key}: {value:.2f}")
            else:
                print(f"{key}: {value}")
        
        # Export merged data
        processor.export_merged_data()
        
        print(f"\nMerged dataset preview:")
        print(merged.head())
        
        return merged
    else:
        print("Failed to load required datasets.")
        return None

if __name__ == "__main__":
    main()