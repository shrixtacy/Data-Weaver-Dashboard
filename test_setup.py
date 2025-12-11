#!/usr/bin/env python3
"""
Test script to verify Data Weaver setup and dependencies
"""

import sys
import os

def test_imports():
    """Test all required imports"""
    print("Testing imports...")
    
    try:
        import pandas as pd
        print("✅ pandas imported successfully")
    except ImportError:
        print("❌ pandas not found - run: pip install pandas")
        return False
    
    try:
        import numpy as np
        print("✅ numpy imported successfully")
    except ImportError:
        print("❌ numpy not found - run: pip install numpy")
        return False
    
    try:
        import streamlit as st
        print("✅ streamlit imported successfully")
    except ImportError:
        print("❌ streamlit not found - run: pip install streamlit")
        return False
    
    try:
        import plotly.express as px
        print("✅ plotly imported successfully")
    except ImportError:
        print("❌ plotly not found - run: pip install plotly")
        return False
    
    return True

def test_data_files():
    """Test data files exist and are readable"""
    print("\nTesting data files...")
    
    orders_file = "data/sample_orders.csv"
    weather_file = "data/example_weather.csv"
    
    if os.path.exists(orders_file):
        print(f"✅ {orders_file} exists")
    else:
        print(f"❌ {orders_file} not found")
        return False
    
    if os.path.exists(weather_file):
        print(f"✅ {weather_file} exists")
    else:
        print(f"❌ {weather_file} not found")
        return False
    
    return True

def test_modules():
    """Test custom modules can be imported"""
    print("\nTesting custom modules...")
    
    sys.path.append('src')
    
    try:
        from weather_fetcher import WeatherFetcher
        print("✅ weather_fetcher module imported successfully")
    except ImportError as e:
        print(f"❌ weather_fetcher import failed: {e}")
        return False
    
    try:
        from data_prep import DataPreprocessor
        print("✅ data_prep module imported successfully")
    except ImportError as e:
        print(f"❌ data_prep import failed: {e}")
        return False
    
    return True

def test_data_processing():
    """Test data processing pipeline"""
    print("\nTesting data processing...")
    
    sys.path.append('src')
    
    try:
        from data_prep import DataPreprocessor
        
        processor = DataPreprocessor()
        orders = processor.load_orders_data("data/sample_orders.csv")
        weather = processor.load_weather_data("data/example_weather.csv")
        
        if not orders.empty and not weather.empty:
            merged = processor.merge_datasets()
            if not merged.empty:
                print(f"✅ Data processing successful - {len(merged)} records merged")
                return True
            else:
                print("❌ Data merging failed")
                return False
        else:
            print("❌ Data loading failed")
            return False
            
    except Exception as e:
        print(f"❌ Data processing failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Data Weaver Setup Test")
    print("=" * 50)
    
    tests = [
        ("Import Dependencies", test_imports),
        ("Data Files", test_data_files),
        ("Custom Modules", test_modules),
        ("Data Processing", test_data_processing)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 ALL TESTS PASSED! Data Weaver is ready to run.")
        print("\nTo start the dashboard:")
        print("  streamlit run src/app.py")
        print("\nTo run the Jupyter notebook:")
        print("  jupyter notebook notebooks/exploration.ipynb")
    else:
        print("❌ Some tests failed. Please install missing dependencies:")
        print("  pip install -r requirements.txt")
    
    return all_passed

if __name__ == "__main__":
    main()