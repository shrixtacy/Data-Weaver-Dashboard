"""
Data Weaver Dashboard - Streamlit Application
Analyzes the relationship between weather patterns and food delivery orders
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add src directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_prep import DataPreprocessor
from weather_fetcher import WeatherFetcher

# Page configuration
st.set_page_config(
    page_title="Data Weaver - Weather & Food Orders Dashboard",
    page_icon="🌤️🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for sleek black theme
st.markdown("""
<style>
    /* Main app background */
    .stApp {
        background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 100%);
        color: #ffffff;
    }
    
    /* Main content area */
    .main .block-container {
        background-color: transparent;
        padding-top: 2rem;
    }
    
    /* Header styling */
    .main-header {
        font-size: 3.5rem;
        background: linear-gradient(45deg, #00d4ff, #ff6b6b, #4ecdc4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
        text-shadow: 0 0 30px rgba(0, 212, 255, 0.3);
    }
    
    /* All headers */
    h1, h2, h3, h4, h5, h6 {
        color: #00d4ff !important;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
    }
    
    /* Subheaders */
    .stMarkdown h3 {
        color: #ff6b6b !important;
        border-bottom: 2px solid #ff6b6b;
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
    }
    
    /* Text styling */
    .stMarkdown, .stText, p, span, div {
        color: #e0e0e0 !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg, .css-1cypcdb, .css-17eq0hr {
        background: linear-gradient(180deg, #1a1a1a 0%, #2d2d2d 100%) !important;
        border-right: 2px solid #00d4ff;
    }
    
    .css-1d391kg .stSelectbox label, 
    .css-1d391kg .stSlider label,
    .css-1d391kg .stDateInput label,
    .css-1d391kg h2 {
        color: #00d4ff !important;
        font-weight: bold;
    }
    
    /* Metric containers */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #2d2d2d 0%, #3d3d3d 100%);
        border: 1px solid #00d4ff;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.1);
        backdrop-filter: blur(10px);
    }
    
    [data-testid="metric-container"] > div {
        color: #ffffff !important;
    }
    
    [data-testid="metric-container"] [data-testid="metric-value"] {
        color: #00d4ff !important;
        font-size: 2rem !important;
        font-weight: bold !important;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
    }
    
    [data-testid="metric-container"] [data-testid="metric-label"] {
        color: #e0e0e0 !important;
        font-weight: 600 !important;
    }
    
    /* Insight box */
    .insight-box {
        background: linear-gradient(135deg, #2d2d2d 0%, #3d3d3d 100%);
        border: 2px solid #4ecdc4;
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        box-shadow: 0 15px 35px rgba(78, 205, 196, 0.1);
        backdrop-filter: blur(10px);
    }
    
    .insight-box h4 {
        color: #4ecdc4 !important;
        margin-bottom: 1.5rem !important;
        font-size: 1.5rem !important;
        text-shadow: 0 0 15px rgba(78, 205, 196, 0.4);
    }
    
    .insight-box ul {
        color: #e0e0e0 !important;
        line-height: 1.8;
    }
    
    .insight-box li {
        margin-bottom: 1rem !important;
        color: #e0e0e0 !important;
    }
    
    .insight-box strong {
        color: #ff6b6b !important;
        text-shadow: 0 0 8px rgba(255, 107, 107, 0.3);
    }
    
    /* Chart containers */
    .stPlotlyChart {
        background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
        border: 1px solid #333333;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    
    /* Data table styling */
    .stDataFrame {
        background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
        border: 1px solid #333333;
        border-radius: 15px;
        overflow: hidden;
    }
    
    /* Input widgets */
    .stSelectbox > div > div {
        background-color: #2d2d2d !important;
        border: 1px solid #00d4ff !important;
        color: #ffffff !important;
    }
    
    .stSlider > div > div > div {
        background-color: #2d2d2d !important;
    }
    
    .stDateInput > div > div {
        background-color: #2d2d2d !important;
        border: 1px solid #00d4ff !important;
        color: #ffffff !important;
    }
    
    /* Checkbox */
    .stCheckbox > label {
        color: #e0e0e0 !important;
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: linear-gradient(45deg, #00d4ff, #4ecdc4) !important;
        color: #000000 !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 0.75rem 2rem !important;
        font-weight: bold !important;
        box-shadow: 0 5px 15px rgba(0, 212, 255, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 212, 255, 0.4) !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #00d4ff !important;
    }
    
    /* Footer */
    .stMarkdown hr {
        border-color: #333333 !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1a1a1a;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(45deg, #00d4ff, #4ecdc4);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(45deg, #4ecdc4, #ff6b6b);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_and_process_data():
    """Load and process data with caching for better performance"""
    processor = DataPreprocessor()
    
    # Try to load from relative paths
    orders_path = "data/sample_orders.csv"
    weather_path = "data/example_weather.csv"
    
    # If running from src directory, adjust paths
    if not os.path.exists(orders_path):
        orders_path = "../data/sample_orders.csv"
        weather_path = "../data/example_weather.csv"
    
    orders = processor.load_orders_data(orders_path)
    weather = processor.load_weather_data(weather_path)
    
    if not orders.empty and not weather.empty:
        merged = processor.merge_datasets()
        return merged, processor.get_summary_stats()
    else:
        return pd.DataFrame(), {}

def create_daily_orders_chart(df):
    """Create interactive line chart for daily orders"""
    fig = px.line(df, x='date', y='total_orders', 
                  title='📈 Daily Order Volume Over Time',
                  labels={'total_orders': 'Number of Orders', 'date': 'Date'})
    
    # Update main line color
    fig.update_traces(line=dict(color='#00d4ff', width=3))
    
    # Add weather condition markers with neon colors
    weather_colors = {
        'Clear': '#FFD700',
        'Partly Cloudy': '#87CEEB', 
        'Cloudy': '#9370DB',
        'Rainy': '#00BFFF',
        'Thunderstorm': '#FF6B6B'
    }
    
    for weather in df['weather_main'].unique():
        weather_data = df[df['weather_main'] == weather]
        fig.add_scatter(x=weather_data['date'], y=weather_data['total_orders'],
                       mode='markers', name=weather,
                       marker=dict(
                           color=weather_colors.get(weather, '#ffffff'), 
                           size=12,
                           line=dict(width=2, color='#ffffff')
                       ))
    
    # Dark theme layout
    fig.update_layout(
        height=500, 
        showlegend=True,
        plot_bgcolor='#1a1a1a',
        paper_bgcolor='#1a1a1a',
        font=dict(color='#e0e0e0', size=12),
        title_font=dict(size=20, color='#00d4ff'),
        xaxis=dict(
            gridcolor='#333333', 
            showgrid=True,
            color='#e0e0e0',
            title_font=dict(color='#4ecdc4')
        ),
        yaxis=dict(
            gridcolor='#333333', 
            showgrid=True,
            color='#e0e0e0',
            title_font=dict(color='#4ecdc4')
        ),
        legend=dict(
            bgcolor='rgba(45, 45, 45, 0.8)',
            bordercolor='#00d4ff',
            borderwidth=1,
            font=dict(color='#e0e0e0')
        )
    )
    return fig

def create_temperature_scatter(df):
    """Create scatter plot of temperature vs order metrics"""
    fig = make_subplots(
        rows=1, cols=2, 
        subplot_titles=('🌡️ Temperature vs Order Count', '💰 Temperature vs Avg Order Value')
    )
    
    # Orders vs Temperature with neon colorscale
    fig.add_trace(
        go.Scatter(x=df['temp'], y=df['total_orders'],
                  mode='markers', name='Order Count',
                  marker=dict(
                      size=12, 
                      color=df['humidity'], 
                      colorscale='Viridis', 
                      showscale=True,
                      colorbar=dict(
                          title=dict(text="Humidity %", font=dict(color='#4ecdc4')),
                          tickfont=dict(color='#e0e0e0'),
                          bgcolor='rgba(45, 45, 45, 0.8)',
                          bordercolor='#4ecdc4',
                          borderwidth=1
                      ),
                      line=dict(width=1, color='#ffffff')
                  )),
        row=1, col=1
    )
    
    # Average order value vs Temperature with different neon colorscale
    fig.add_trace(
        go.Scatter(x=df['temp'], y=df['avg_order_value'],
                  mode='markers', name='Avg Order Value',
                  marker=dict(
                      size=12, 
                      color=df['wind_speed'],
                      colorscale='Plasma', 
                      showscale=True,
                      colorbar=dict(
                          title=dict(text="Wind Speed", font=dict(color='#ff6b6b')),
                          tickfont=dict(color='#e0e0e0'),
                          bgcolor='rgba(45, 45, 45, 0.8)',
                          bordercolor='#ff6b6b',
                          borderwidth=1,
                          x=1.1
                      ),
                      line=dict(width=1, color='#ffffff')
                  )),
        row=1, col=2
    )
    
    # Dark theme styling
    fig.update_xaxes(
        title_text="Temperature (°C)", 
        gridcolor='#333333', 
        showgrid=True,
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    fig.update_yaxes(
        title_text="Number of Orders", 
        row=1, col=1, 
        gridcolor='#333333', 
        showgrid=True,
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    fig.update_yaxes(
        title_text="Average Order Value (₹)", 
        row=1, col=2, 
        gridcolor='#333333', 
        showgrid=True,
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    
    fig.update_layout(
        height=500, 
        showlegend=False,
        plot_bgcolor='#1a1a1a',
        paper_bgcolor='#1a1a1a',
        font=dict(color='#e0e0e0', size=12),
        title_font=dict(size=18, color='#00d4ff')
    )
    
    return fig

def create_weather_impact_chart(df):
    """Create bar chart showing order patterns by weather condition"""
    weather_stats = df.groupby('weather_main').agg({
        'total_orders': 'mean',
        'avg_order_value': 'mean',
        'total_revenue': 'mean'
    }).round(2)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('🌤️ Avg Orders by Weather', '💵 Avg Revenue by Weather')
    )
    
    # Neon gradient colors for bars
    neon_colors_orders = ['#00d4ff', '#4ecdc4', '#ff6b6b', '#ffd93d', '#6c5ce7']
    neon_colors_revenue = ['#fd79a8', '#fdcb6e', '#6c5ce7', '#00b894', '#e17055']
    
    fig.add_trace(
        go.Bar(
            x=weather_stats.index, 
            y=weather_stats['total_orders'],
            name='Avg Orders', 
            marker=dict(
                color=neon_colors_orders[:len(weather_stats)],
                line=dict(color='#ffffff', width=2)
            ),
            text=weather_stats['total_orders'], 
            textposition='auto',
            textfont=dict(color='#ffffff', size=12, family='Arial Black')
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(
            x=weather_stats.index, 
            y=weather_stats['total_revenue'],
            name='Avg Revenue', 
            marker=dict(
                color=neon_colors_revenue[:len(weather_stats)],
                line=dict(color='#ffffff', width=2)
            ),
            text=weather_stats['total_revenue'], 
            textposition='auto',
            textfont=dict(color='#ffffff', size=12, family='Arial Black')
        ),
        row=1, col=2
    )
    
    # Dark theme styling
    fig.update_xaxes(
        title_text="Weather Condition", 
        gridcolor='#333333',
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    fig.update_yaxes(
        title_text="Average Orders", 
        row=1, col=1, 
        gridcolor='#333333', 
        showgrid=True,
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    fig.update_yaxes(
        title_text="Average Revenue (₹)", 
        row=1, col=2, 
        gridcolor='#333333', 
        showgrid=True,
        color='#e0e0e0',
        title_font=dict(color='#4ecdc4')
    )
    
    fig.update_layout(
        height=450, 
        showlegend=False,
        plot_bgcolor='#1a1a1a',
        paper_bgcolor='#1a1a1a',
        font=dict(color='#e0e0e0', size=12),
        title_font=dict(size=18, color='#00d4ff')
    )
    
    return fig

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🌤️ Data Weaver Dashboard 🍕</h1>', unsafe_allow_html=True)
    st.markdown('<h3 style="text-align: center; color: #ff6b6b; margin-bottom: 3rem;">⚡ Analyzing Weather Impact on Food Delivery Orders ⚡</h3>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading and processing data..."):
        df, stats = load_and_process_data()
    
    if df.empty:
        st.error("❌ Could not load data. Please check if data files exist in the 'data' directory.")
        st.stop()
    
    # Sidebar filters
    st.sidebar.header("📊 Dashboard Filters")
    
    # Date range filter
    min_date = df['date'].min()
    max_date = df['date'].max()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Weather filter
    weather_options = ['All'] + list(df['weather_main'].unique())
    selected_weather = st.sidebar.selectbox("Filter by Weather", weather_options)
    
    # Temperature range filter
    temp_range = st.sidebar.slider(
        "Temperature Range (°C)",
        float(df['temp'].min()),
        float(df['temp'].max()),
        (float(df['temp'].min()), float(df['temp'].max()))
    )
    
    # Apply filters
    filtered_df = df.copy()
    
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['date'] >= date_range[0]) & 
            (filtered_df['date'] <= date_range[1])
        ]
    
    if selected_weather != 'All':
        filtered_df = filtered_df[filtered_df['weather_main'] == selected_weather]
    
    filtered_df = filtered_df[
        (filtered_df['temp'] >= temp_range[0]) & 
        (filtered_df['temp'] <= temp_range[1])
    ]
    
    # Key Metrics
    st.header("📈 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", f"{filtered_df['total_orders'].sum():,}")
    
    with col2:
        st.metric("Total Revenue", f"₹{filtered_df['total_revenue'].sum():,.0f}")
    
    with col3:
        st.metric("Avg Temperature", f"{filtered_df['temp'].mean():.1f}°C")
    
    with col4:
        st.metric("Days Analyzed", len(filtered_df))
    
    # Insights Box
    if not filtered_df.empty:
        temp_corr = filtered_df['temp'].corr(filtered_df['total_orders'])
        humidity_corr = filtered_df['humidity'].corr(filtered_df['total_orders'])
        
        st.markdown(f"""
        <div class="insight-box">
        <h4>🔍 Key Insights</h4>
        <ul>
        <li><strong>Temperature-Orders Correlation:</strong> <span style="color: #00d4ff;">{temp_corr:.3f}</span> 
        <span style="color: #4ecdc4;">{'(Positive - more orders on warmer days)' if temp_corr > 0.1 else '(Negative - fewer orders on warmer days)' if temp_corr < -0.1 else '(Weak correlation)'}</span></li>
        <li><strong>Humidity Impact:</strong> <span style="color: #00d4ff;">{humidity_corr:.3f}</span> <span style="color: #4ecdc4;">correlation with order volume</span></li>
        <li><strong>Best Weather for Orders:</strong> <span style="color: #ffd93d;">{filtered_df.groupby('weather_main')['total_orders'].mean().idxmax()}</span></li>
        <li><strong>Peak Order Day:</strong> <span style="color: #ffd93d;">{filtered_df.loc[filtered_df['total_orders'].idxmax(), 'date'].strftime('%Y-%m-%d')}</span> 
        <span style="color: #4ecdc4;">({filtered_df['total_orders'].max()} orders)</span></li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts
    st.header("📊 Data Visualizations")
    
    # Daily orders trend
    st.subheader("Daily Order Trends")
    if not filtered_df.empty:
        daily_chart = create_daily_orders_chart(filtered_df)
        st.plotly_chart(daily_chart, width='stretch')
    
    # Temperature analysis
    st.subheader("Temperature Impact Analysis")
    if not filtered_df.empty:
        temp_chart = create_temperature_scatter(filtered_df)
        st.plotly_chart(temp_chart, width='stretch')
    
    # Weather condition analysis
    st.subheader("Weather Condition Impact")
    if not filtered_df.empty:
        weather_chart = create_weather_impact_chart(filtered_df)
        st.plotly_chart(weather_chart, width='stretch')
    
    # Data Table
    st.header("📋 Detailed Data")
    
    # Display options
    col1, col2 = st.columns(2)
    with col1:
        show_raw_data = st.checkbox("Show Raw Data Table")
    with col2:
        rows_to_show = st.selectbox("Rows to Display", [10, 25, 50, 100])
    
    if show_raw_data:
        st.dataframe(
            filtered_df.head(rows_to_show),
            width='stretch'
        )
    
    # Download option
    if not filtered_df.empty:
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv,
            file_name=f"weather_orders_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown('<hr style="border: 1px solid #333333; margin: 3rem 0;">', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; color: #4ecdc4; font-size: 1.1rem;">'
        '⚡ <strong style="color: #00d4ff;">Data Weaver Dashboard</strong> ⚡ | '
        'Built with <span style="color: #ff6b6b;">❤️</span> using Streamlit & Plotly | '
        '<span style="color: #ffd93d;">Weather</span> ❤️ <span style="color: #ffd93d;">Food Analytics</span>'
        '</p>', 
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()