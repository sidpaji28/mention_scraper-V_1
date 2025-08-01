import pandas as pd
import streamlit as st
import altair as alt
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Mention Tracker Dashboard", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for a professional design with floating graph
st.markdown("""
<style>
    /* Import professional font */
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&display=swap');
    
    /* Main theme colors */
    :root {
        --primary-gradient: linear-gradient(135deg, #1e3a8a 0%, #5b21b6 50%, #9333ea 100%);
        --secondary-gradient: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
        --success-color: #14b8a6;
        --warning-color: #f59e0b;
        --error-color: #dc2626;
        --background: linear-gradient(160deg, #1e293b 0%, #0f172a 100%);
        --surface: rgba(255, 255, 255, 0.1); /* Reduced opacity for glass effect */
        --surface-hover: rgba(255, 255, 255, 0.2);
        --text-primary: #ffffff;
        --text-secondary: #d1d5db;
        --border: rgba(209, 213, 219, 0.2);
        --shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        --shadow-hover: 0 8px 20px rgba(0, 0, 0, 0.4), 0 0 10px rgba(91, 33, 182, 0.2);
        --accent: #5b21b6;
    }
    
    /* Global styling */
    .main .block-container {
        padding: 3rem 2.5rem;
        background: var(--background);
        min-height: 100vh;
        border-radius: 16px;
        overflow: hidden;
    }
    
    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {visibility: hidden;}
    
    /* Typography */
    * {
        font-family: 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }
    
    /* Modern header */
    .dashboard-header {
        background: var(--primary-gradient);
        padding: 4rem 2.5rem;
        border-radius: 20px;
        margin: 2rem 0 3.5rem 0;
        text-align: center;
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: var(--shadow);
        position: relative;
        overflow: hidden;
    }
    
    .dashboard-header h1 {
        color: white !important;
        font-size: 3.2rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
        text-shadow: 0 3px 8px rgba(0,0,0,0.2);
        letter-spacing: -0.03em;
        position: relative;
        z-index: 1;
    }
    
    .dashboard-header p {
        color: var(--text-secondary) !important;
        font-size: 1.3rem !important;
        margin-top: 0.8rem !important;
        font-weight: 400;
        opacity: 0.9;
        position: relative;
        z-index: 1;
    }
    
    /* Metric cards with glass effect */
    .metric-card {
        background: var(--surface);
        backdrop-filter: blur(15px);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 2rem;
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow);
    }
    
    .metric-card:hover {
        background: var(--surface-hover);
        transform: translateY(-8px) scale(1.02);
        box-shadow: var(--shadow-hover);
        border-color: rgba(91, 33, 182, 0.4);
    }
    
    /* Section headers */
    .section-title {
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: white !important;
        margin: 3rem 0 1.5rem 0 !important;
        position: relative;
        padding-left: 1.5rem;
        overflow: hidden;
    }
    
    .section-title::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 0;
        height: 3px;
        background: var(--secondary-gradient);
        transition: width 0.5s ease;
    }
    
    .section-title:hover::after {
        width: 100%;
    }
    
    /* Filter section with glass effect */
    .filter-panel {
        background: var(--surface);
        backdrop-filter: blur(15px);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 2.25rem;
        margin-bottom: 3rem;
        box-shadow: var(--shadow);
        position: relative;
        overflow: hidden;
    }
    
    .filter-panel h3 {
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.8rem !important;
    }
    
    /* Chart container with floating graph */
    .chart-section {
        position: relative;
        padding: 2.25rem;
        margin: 2.5rem 0;
        box-shadow: var(--shadow);
        overflow: visible;
    }
    
    .chart-section .chart-content {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%) translateZ(0);
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        box-shadow: var(--shadow);
        background: transparent;
        border: none;
        padding: 0;
    }
    
    .chart-section:hover .chart-content {
        transform: translate(-50%, -60%) translateZ(20px) rotateX(5deg) scale(1.05);
        box-shadow: var(--shadow-hover);
    }
    
    /* Table with glass effect */
    .stDataFrame {
        background: var(--surface);
        border-radius: 14px;
        border: 1px solid var(--border);
        overflow: hidden;
        box-shadow: var(--shadow);
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        transform-style: preserve-3d;
        perspective: 1000px;
    }
    
    .stDataFrame:hover {
        box-shadow: var(--shadow-hover);
        transform: translateY(-10px) rotateX(5deg) scale(1.02);
    }
    
    .stDataFrame tbody tr:hover {
        background: rgba(91, 33, 182, 0.05) !important;
        transition: background 0.3s ease;
    }
    
    /* Metric container styling */
    [data-testid="metric-container"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
    }
    
    [data-testid="metric-container"] > div {
        background: var(--surface) !important;
        backdrop-filter: blur(15px);
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: 2rem !important;
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow);
    }
    
    [data-testid="metric-container"] > div:hover {
        background: var(--surface-hover) !important;
        transform: translateY(-8px) scale(1.02);
        box-shadow: var(--shadow-hover) !important;
        border-color: rgba(91, 33, 182, 0.4) !important;
    }
    
    /* Metric labels */
    [data-testid="metric-container"] > div > div > div > div:first-child {
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.2rem !important;
    }
    
    /* Input styling with animated focus */
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 1px solid var(--border) !important;
        background: var(--surface) !important;
        padding: 0.9rem 1.25rem !important;
        font-family: 'Montserrat', sans-serif !important;
        font-size: 1rem;
        box-shadow: var(--shadow);
        color: var(--text-primary) !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 4px rgba(91, 33, 182, 0.2) !important;
        transform: scale(1.01);
    }
    
    /* Multiselect styling */
    .stMultiSelect > div > div {
        border-radius: 12px !important;
        border: 1px solid var(--border) !important;
        background: var(--surface) !important;
        font-size: 1rem;
        box-shadow: var(--shadow);
        color: var(--text-primary) !important;
    }
    
    .stMultiSelect > div > div:hover {
        border-color: rgba(91, 33, 182, 0.4) !important;
    }
    
    /* Info boxes */
    .stInfo {
        background: linear-gradient(135deg, rgba(20, 184, 166, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%) !important;
        border: 1px solid rgba(14, 184, 166, 0.3) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(15px);
        padding: 1.25rem;
        box-shadow: var(--shadow);
        color: var(--text-primary) !important;
        font-weight: 500 !important;
    }
    
    /* Error styling */
    .stError {
        background: linear-gradient(135deg, rgba(220, 38, 38, 0.1) 0%, rgba(185, 28, 28, 0.1) 100%) !important;
        border: 1px solid rgba(220, 38, 38, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.25rem;
        box-shadow: var(--shadow);
        color: var(--text-primary) !important;
        font-weight: 500 !important;
    }
    
    /* Footer */
    .dashboard-footer {
        background: var(--primary-gradient);
        padding: 2.5rem;
        border-radius: 16px;
        text-align: center;
        margin-top: 4rem;
        color: white !important;
        font-weight: 500 !important;
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: var(--shadow);
        position: relative;
        overflow: hidden;
    }
    
    .dashboard-footer p {
        color: white !important;
        font-weight: 500 !important;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .dashboard-header h1 {
            font-size: 2.4rem !important;
        }
        
        .dashboard-header {
            padding: 2.5rem 1.5rem;
            margin: 1.5rem 0 2rem 0;
        }
        
        .chart-section, .filter-panel {
            padding: 1.75rem;
        }
        
        .metric-card, [data-testid="metric-container"] > div {
            padding: 1.5rem !important;
        }
        
        .section-title {
            font-size: 1.8rem !important;
            padding-left: 1rem;
        }
        
        .dashboard-footer {
            padding: 2rem;
            margin-top: 2.5rem;
        }
    }
    
    @media (max-width: 480px) {
        .dashboard-header h1 {
            font-size: 2rem !important;
        }
        
        .dashboard-header p {
            font-size: 1.1rem !important;
        }
        
        .chart-section, .filter-panel {
            padding: 1.25rem;
        }
    }
    
    /* Smooth animations */
    * {
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown("""
<div class="dashboard-header">
    <h1>📊 Mention Tracker Dashboard</h1>
    <p>Real-time monitoring and analytics for 'Rites Ltd' mentions</p>
</div>
""", unsafe_allow_html=True)

# Load data with enhanced error handling
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("mentions.csv", parse_dates=["date"], dayfirst=True)
        return df, None
    except Exception as e:
        return None, str(e)

df, error = load_data()

if error:
    st.error(f"❌ Failed to load mentions.csv: {error}")
    st.info("💡 Please ensure the mentions.csv file exists in the same directory as this script.")
    st.stop()

# Data preprocessing
if 'date' in df.columns:
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['is_date_missing'] = df['date'].isna()
    df['date'] = df['date'].fillna(pd.Timestamp("today"))
    df.sort_values(by='date', inplace=True)

# Filter section
st.markdown('<div class="filter-panel">', unsafe_allow_html=True)
st.markdown("### 🔍 **Filter Options**")
source_filter = st.multiselect(
    "Select Sources to Display",
    options=sorted(df['source'].unique()),
    default=list(df['source'].unique()),
    help="Choose which sources you want to include in the analysis"
)
st.markdown('</div>', unsafe_allow_html=True)

# Apply filters
df_filtered = df[df['source'].isin(source_filter)] if source_filter else df

# Metrics section
st.markdown('<h2 class="section-title">🔢 Mentions Overview</h2>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="📊 Total Mentions", 
        value=len(df_filtered),
        help="Total number of mentions found"
    )

with col2:
    st.metric(
        label="📅 With Dates", 
        value=(~df_filtered['is_date_missing']).sum(),
        help="Mentions that have valid dates"
    )

with col3:
    st.metric(
        label="❓ Missing Dates", 
        value=df_filtered['is_date_missing'].sum(),
        help="Mentions without valid dates"
    )

with col4:
    st.metric(
        label="📰 Unique Sources", 
        value=df_filtered['source'].nunique(),
        help="Number of different sources"
    )

# Time series chart
st.markdown('<h2 class="section-title">📈 Mentions Over Time</h2>', unsafe_allow_html=True)
st.markdown('<div class="chart-section"><div class="chart-content">', unsafe_allow_html=True)

df_dated = df_filtered[~df_filtered['is_date_missing']]
if not df_dated.empty:
    daily_mentions = df_dated.groupby(df_dated['date'].dt.date).size().reset_index(name='Mentions')
    
    mentions_chart = alt.Chart(daily_mentions).mark_area(
        color="#5b21b6",
        interpolate='monotone',
        opacity=0.75,
        stroke="#9333ea",
        strokeWidth=2
    ).encode(
        x=alt.X('date:T', title='Date', axis=alt.Axis(labelAngle=-45, labelColor="white", titleColor="white")),
        y=alt.Y('Mentions:Q', title='Number of Mentions', axis=alt.Axis(labelColor="white", titleColor="white")),
        tooltip=['date:T', 'Mentions:Q']
    ).properties(
        height=350,
        title=alt.TitleParams(
            text="Daily Mention Trends",
            fontSize=16,
            fontWeight='bold',
            color='white'
        )
    )
    
    st.altair_chart(mentions_chart, use_container_width=True)
else:
    st.info("📊 No dated mentions available for the time series chart.")

st.markdown('</div></div>', unsafe_allow_html=True)

# Sentiment analysis
if 'positive_pct' in df_filtered.columns and 'negative_pct' in df_filtered.columns:
    st.markdown('<h2 class="section-title">💭 Sentiment Analysis</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="chart-section"><div class="chart-content">', unsafe_allow_html=True)
        if not df_dated.empty:
            sentiment_trend = df_dated.groupby(df_dated['date'].dt.date).agg({
                'positive_pct': 'mean',
                'negative_pct': 'mean'
            }).reset_index()
            
            # Reshape data for Altair
            sentiment_melted = sentiment_trend.melt(
                id_vars=['date'], 
                value_vars=['positive_pct', 'negative_pct'],
                var_name='Sentiment Type', 
                value_name='Percentage'
            )
            
            sentiment_chart = alt.Chart(sentiment_melted).mark_line(
                point=True,
                strokeWidth=3
            ).encode(
                x=alt.X('date:T', title='Date', axis=alt.Axis(labelAngle=-45, labelColor="white", titleColor="white")),
                y=alt.Y('Percentage:Q', title='Sentiment Percentage (%)', axis=alt.Axis(labelColor="white", titleColor="white"), scale=alt.Scale(domain=[0, 100])),
                color=alt.Color(
                    'Sentiment Type:N',
                    scale=alt.Scale(
                        domain=['positive_pct', 'negative_pct'],
                        range=['#14b8a6', '#dc2626']
                    ),
                    legend=alt.Legend(title="Sentiment", labelColor="white", titleColor="white")
                ),
                tooltip=['date:T', 'Sentiment Type:N', 'Percentage:Q']
            ).properties(
                height=300,
                title=alt.TitleParams(
                    text="Sentiment Trends Over Time",
                    fontSize=16,
                    fontWeight='bold',
                    color='white'
                )
            )
            
            st.altair_chart(sentiment_chart, use_container_width=True)
        st.markdown('</div></div>', unsafe_allow_html=True)
    
    with col2:
        avg_positive = df_filtered['positive_pct'].mean()
        avg_negative = df_filtered['negative_pct'].mean()
        
        st.metric(
            label="😊 Avg Positive",
            value=f"{avg_positive:.1f}%",
            delta=f"{avg_positive - 50:.1f}%" if avg_positive > 50 else f"{avg_positive - 50:.1f}%"
        )
        
        st.metric(
            label="😞 Avg Negative",
            value=f"{avg_negative:.1f}%",
            delta=f"{avg_negative - 50:.1f}%" if avg_negative < 50 else f"{avg_negative - 50:.1f}%"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)

# Data table section
st.markdown('<h2 class="section-title">📋 Detailed Mentions Data</h2>', unsafe_allow_html=True)

# Add search functionality
search_term = st.text_input("🔍 Search in titles:", placeholder="Enter keywords to search...")

df_display = df_filtered[['date', 'source', 'title', 'sentiment', 'positive_pct', 'negative_pct', 'link']].sort_values(
    by='date', ascending=False
).copy()

# Apply search filter
if search_term:
    df_display = df_display[df_display['title'].str.contains(search_term, case=False, na=False)]

# Format the data
df_display['date'] = df_display['date'].dt.strftime('%Y-%m-%d %H:%M')
df_display['positive_pct'] = df_display['positive_pct'].round(1)
df_display['negative_pct'] = df_display['negative_pct'].round(1)

# Display pagination info
st.info(f"📊 Showing {len(df_display)} mentions (filtered from {len(df_filtered)} total)")

# Display the dataframe with custom styling
st.dataframe(
    df_display,
    use_container_width=True,
    hide_index=True,
    column_config={
        "date": st.column_config.DatetimeColumn("Date", format="DD/MM/YYYY HH:mm"),
        "source": st.column_config.TextColumn("Source", width="small"),
        "title": st.column_config.TextColumn("Title", width="large"),
        "sentiment": st.column_config.TextColumn("Sentiment", width="small"),
        "positive_pct": st.column_config.NumberColumn("Positive %", format="%.1f%%"),
        "negative_pct": st.column_config.NumberColumn("Negative %", format="%.1f%%"),
        "link": st.column_config.LinkColumn("Link", display_text="🔗 Open")
    }
)

# Footer
st.markdown("""
<div class="dashboard-footer">
    <p>Built with ❤️ using Streamlit | Last updated: """ + datetime.now().strftime("%Y-%m-%d %H:%M") + """</p>
</div>
""", unsafe_allow_html=True)