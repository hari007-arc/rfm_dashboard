import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
from streamlit_option_menu import option_menu

# Page configuration
st.set_page_config(page_title="RFM Analytics", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

# --- CUSTOM CSS FOR BLUE & WHITE THEME ---
st.markdown("""
<style>
    /* Global Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main App Background Image */
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?q=80&w=2564&auto=format&fit=crop");
        background-size: cover;
        background-attachment: fixed;
        background-position: center;
    }
    
    /* Sidebar Styling (Dark Theme from reference) */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b0c10 0%, #100f1a 60%, #2f195f 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.05);
        color: white;
    }
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* White Cards without outer box */
    .metric-card {
        background-color: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(8px);
        border: none;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    
    .metric-title {
        font-size: 0.95rem;
        font-weight: 600;
        color: #3f4254;
        margin-bottom: 10px;
    }
    
    .metric-value-container {
        display: flex;
        align-items: baseline;
        gap: 10px;
    }
    
    .metric-value {
        font-size: 1.8rem; /* Reduced size as requested */
        font-weight: 700;
        color: #181c32;
    }
    
    .metric-trend {
        font-size: 0.85rem;
        font-weight: 600;
        color: #50cd89; /* Green for positive */
        background-color: #e8fff3;
        padding: 4px 8px;
        border-radius: 4px;
    }
    
    /* Headers */
    h1, h2, h3, h4 {
        color: #181c32 !important;
        font-weight: 700 !important;
    }
    
    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #a1a5b7;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        color: #009ef7;
        border-bottom: 2px solid #009ef7;
    }
    
    /* Pill Filters (like the top of the reference image) */
    .pill-container {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
        flex-wrap: wrap;
    }
    .pill {
        background-color: #ffffff;
        border: 1px solid #eaedf2;
        color: #7e8299;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .pill.active {
        color: #009ef7;
        border-color: #009ef7;
        background-color: #f1faff;
    }

    hr {
        border-color: #eaedf2;
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Data loading function
@st.cache_data
def load_data():
    if not os.path.exists("transactions.csv"):
        st.warning("Data file not found. Generating sample data...")
        import generate_data
        generate_data.generate_sample_data()
    
    df = pd.read_csv("transactions.csv", parse_dates=["TransactionDate"])
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# --- RFM CALCULATION ---
analysis_date = df['TransactionDate'].max() + pd.Timedelta(days=1)

rfm = df.groupby('CustomerID').agg({
    'TransactionDate': lambda x: (analysis_date - x.max()).days,
    'TransactionID': 'count',
    'Amount': 'sum'
}).rename(columns={
    'TransactionDate': 'Recency',
    'TransactionID': 'Frequency',
    'Amount': 'Monetary'
})

r_labels = range(5, 0, -1) 
f_labels = range(1, 6)
m_labels = range(1, 6)

try:
    rfm['R'] = pd.qcut(rfm['Recency'].rank(method='first'), q=5, labels=r_labels).astype(int)
    rfm['F'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=f_labels).astype(int)
    rfm['M'] = pd.qcut(rfm['Monetary'].rank(method='first'), q=5, labels=m_labels).astype(int)
except ValueError as e:
    st.error(f"Error in quintile calculation: {e}")

rfm['RFM_Score'] = rfm['R'].astype(str) + rfm['F'].astype(str) + rfm['M'].astype(str)
rfm['RFM_Score_Sum'] = rfm[['R', 'F', 'M']].sum(axis=1)

def segment_customer(df):
    if df['RFM_Score_Sum'] >= 13: return 'Champions'
    elif df['RFM_Score_Sum'] >= 10: return 'Loyal Customers'
    elif df['RFM_Score_Sum'] >= 7: return 'Potential Loyalist'
    elif df['R'] <= 2 and df['F'] >= 3: return 'At Risk'
    elif df['R'] <= 2 and df['M'] >= 4: return 'Cant Lose Them'
    elif df['RFM_Score_Sum'] >= 5: return 'Needs Attention'
    else: return 'Hibernating'

rfm['Segment'] = rfm.apply(segment_customer, axis=1)
rfm.reset_index(inplace=True)

# Colors matching the blue/white/clean theme
theme_blue = '#3b82f6'
theme_light_blue = '#eff6ff'
segment_colors = {
    'Champions': '#10b981', 'Loyal Customers': '#3b82f6', 'Potential Loyalist': '#6366f1',
    'Cant Lose Them': '#8b5cf6', 'Needs Attention': '#f59e0b', 'At Risk': '#ef4444', 'Hibernating': '#9ca3af'
}

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.markdown("""
    <div style='padding: 10px 10px 30px 10px;'>
        <h2 style='margin: 0; color: white; font-size: 1.4rem; display: flex; align-items: center; gap: 8px;'>
            <span style='font-size: 1.6rem;'>❖</span> RFM Engine
        </h2>
        <span style='color: #8b8f9e; font-size: 0.75rem; font-weight: 500; margin-left: 32px;'>Analytics & Deep Data</span>
    </div>
    """, unsafe_allow_html=True)
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Segments", "Data Explorer"],
        icons=["house", "pie-chart", "table"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0 10px!important", "background-color": "#0b0c10!important", "border": "none!important", "box-shadow": "none!important"},
            "icon": {"color": "#8b8f9e", "font-size": "16px"}, 
            "nav-link": {"font-size": "14px", "font-weight": "500", "text-align": "left", "margin":"4px 0", "padding":"10px 15px", "border-radius":"8px", "--hover-color": "rgba(255,255,255,0.05)", "color": "#c4c5cf"},
            "nav-link-selected": {"background-color": "rgba(255,255,255,0.1)", "color": "white", "icon-color": "white", "font-weight": "600"},
        }
    )

# --- ROUTING LOGIC ---
if selected == "Dashboard":
    # --- MAIN HEADER ---
    st.title("Customer RFM Analytics")
    st.markdown("""
    <div class="pill-container">
        <div class="pill active">#high_value</div>
        <div class="pill">#at_risk</div>
        <div class="pill">#recent_buyers</div>
        <div class="pill">#loyalty_program</div>
    </div>
    """, unsafe_allow_html=True)

    # --- TOP CARDS ROW ---
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Customers <span style='color:#a1a5b7;font-weight:400;'>ℹ️</span></div>
            <div class="metric-value-container">
                <div class="metric-value">{len(rfm):,}</div>
                <div class="metric-trend">↑ 12%</div>
            </div>
            <div style="font-size:0.75rem; color:#a1a5b7; margin-top:10px;">Last 30 days</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Lifetime Revenue <span style='color:#a1a5b7;font-weight:400;'>ℹ️</span></div>
            <div class="metric-value-container">
                <div class="metric-value">₹ {rfm['Monetary'].sum()/1000:,.1f}k</div>
                <div class="metric-trend" style="background-color:#fff5f8; color:#f1416c;">↓ 3%</div>
            </div>
            <div style="font-size:0.75rem; color:#a1a5b7; margin-top:10px;">Last 30 days</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Orders <span style='color:#a1a5b7;font-weight:400;'>ℹ️</span></div>
            <div class="metric-value-container">
                <div class="metric-value">{df['TransactionID'].nunique():,}</div>
                <div class="metric-trend">↑ 8%</div>
            </div>
            <div style="font-size:0.75rem; color:#a1a5b7; margin-top:10px;">Last 30 days</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        aov = rfm['Monetary'].sum() / df['TransactionID'].nunique()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Avg Order Value <span style='color:#a1a5b7;font-weight:400;'>ℹ️</span></div>
            <div class="metric-value-container">
                <div class="metric-value">₹ {aov:,.0f}</div>
                <div class="metric-trend">↑ 5%</div>
            </div>
            <div style="font-size:0.75rem; color:#a1a5b7; margin-top:10px;">Last 30 days</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("### Revenue Trends")
    st.markdown("""
    <div style="display:flex; gap:15px; margin-bottom:10px;">
        <span style="color:#009ef7; font-weight:600; font-size:0.85rem;">Today</span>
        <span style="color:#a1a5b7; font-weight:600; font-size:0.85rem;">Yesterday</span>
        <span style="color:#a1a5b7; font-weight:600; font-size:0.85rem;">Last 7 Days</span>
        <span style="background-color:#e4e6ef; color:#3f4254; font-weight:600; font-size:0.85rem; padding: 2px 8px; border-radius:4px;">Last 30 Days</span>
        <span style="color:#a1a5b7; font-weight:600; font-size:0.85rem;">This Month</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Large Area Chart
    df['Month_Year'] = df['TransactionDate'].dt.to_period('M').astype(str)
    monthly_rev = df.groupby('Month_Year')['Amount'].sum().reset_index()
    
    fig_area = px.area(monthly_rev, x='Month_Year', y='Amount', markers=True)
    fig_area.update_traces(
        line_color='#009ef7', 
        line_width=3, 
        marker=dict(size=8, color='#009ef7', symbol='circle'),
        fillcolor='rgba(0, 158, 247, 0.2)'
    )
    fig_area.update_layout(
        plot_bgcolor='rgba(255,255,255,0.7)',
        paper_bgcolor='rgba(255,255,255,0.7)',
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(showgrid=True, gridcolor='rgba(234, 237, 242, 0.8)', title="Revenue (₹)", zeroline=False),
        hovermode="x unified",
        margin=dict(t=20, b=20, l=0, r=0),
        height=280
    )
    st.plotly_chart(fig_area, use_container_width=True)

elif selected == "Segments":
    st.title("Customer Segments")
    st.markdown("<p style='color:#a1a5b7;'>Deep dive into behavioral segments derived from RFM scores.</p>", unsafe_allow_html=True)
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Segment Distribution")
        segment_counts = rfm['Segment'].value_counts().reset_index()
        segment_counts.columns = ['Segment', 'Count']
        fig_pie = px.pie(segment_counts, values='Count', names='Segment', hole=0.6, color='Segment', color_discrete_map=segment_colors)
        fig_pie.update_traces(textinfo='percent+label', marker=dict(line=dict(color='#ffffff', width=2)))
        fig_pie.update_layout(
            paper_bgcolor='rgba(255,255,255,0.7)', 
            showlegend=False, margin=dict(t=20, b=20, l=0, r=0), height=400
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_b:
        st.markdown("#### Revenue by Segment")
        segment_rev = rfm.groupby('Segment')['Monetary'].sum().reset_index().sort_values('Monetary', ascending=False)
        fig_bar = px.bar(segment_rev, y='Segment', x='Monetary', orientation='h', color='Segment', color_discrete_map=segment_colors)
        fig_bar.update_layout(
            plot_bgcolor='rgba(255,255,255,0.7)', paper_bgcolor='rgba(255,255,255,0.7)',
            showlegend=False, xaxis=dict(showgrid=True, gridcolor='#eaedf2', title="Revenue (₹)"), yaxis=dict(showgrid=False, title=""),
            margin=dict(t=20, b=20, l=0, r=0), height=400
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    st.markdown("#### RFM Scatter Analysis")
    fig_scatter = px.scatter(
        rfm, x='Recency', y='Monetary', size='Frequency', color='Segment', hover_name='CustomerID',
        hover_data=['R', 'F', 'M'], color_discrete_map=segment_colors, opacity=0.7, size_max=40
    )
    fig_scatter.update_layout(
        plot_bgcolor='rgba(255,255,255,0.7)', paper_bgcolor='rgba(255,255,255,0.7)',
        xaxis=dict(showgrid=True, gridcolor='#eaedf2', title="Recency (Days)", autorange="reversed"),
        yaxis=dict(showgrid=True, gridcolor='#eaedf2', title="Monetary (₹)"),
        margin=dict(t=20, b=20, l=0, r=0), height=400
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

elif selected == "Data Explorer":
    st.markdown("### Raw Customer Data")
    st.markdown("<p style='color:#a1a5b7;'>View, filter, and export the raw scored customer data.</p>", unsafe_allow_html=True)
    
    display_df = rfm[['CustomerID', 'Segment', 'Recency', 'Frequency', 'Monetary', 'R', 'F', 'M', 'RFM_Score']].copy()
    display_df['Monetary'] = display_df['Monetary'].apply(lambda x: f"₹ {x:,.2f}")
    
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=400)
