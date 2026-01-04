"""
SmartStock Guardian+ Dashboard
Production-ready inventory intelligence for NGOs, hospitals, and public distribution systems
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import custom components
from components.heatmap import render_inventory_heatmap
from components.alerts import render_alerts_dashboard
from components.reorder import render_reorder_recommendations
from components.transfers import render_transfer_management
from components.risks import render_risk_overlay
from components.simulator import render_scenario_simulator
from components.sharing import render_collaboration_hub

# Page configuration
st.set_page_config(
    page_title="SmartStock Guardian+",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4, #2ca02c);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #1f77b4;
    }
    .critical-alert {
        background: #ffebee;
        border-left: 4px solid #f44336;
        padding: 1rem;
        border-radius: 4px;
        margin: 0.5rem 0;
    }
    .warning-alert {
        background: #fff3e0;
        border-left: 4px solid #ff9800;
        padding: 1rem;
        border-radius: 4px;
        margin: 0.5rem 0;
    }
    .safe-status {
        background: #e8f5e8;
        border-left: 4px solid #4caf50;
        padding: 1rem;
        border-radius: 4px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_sample_data():
    """Load sample data for demonstration"""
    # Sample inventory health data
    inventory_data = pd.DataFrame({
        'location': ['Hospital_A', 'Hospital_A', 'Hospital_A', 'NGO_Center_B', 'NGO_Center_B', 'NGO_Center_B', 
                    'Health_Center_C', 'Health_Center_C', 'Health_Center_C'] * 3,
        'item': ['Surgical_Masks', 'Gloves_Nitrile', 'Antibiotics_Amoxicillin', 'Rice_50kg', 'Cooking_Oil_5L', 
                'Water_Purification_Tablets', 'Emergency_Blankets', 'First_Aid_Kits', 'Oral_Rehydration_Salts'] * 3,
        'current_stock': [900, 1870, 455, 165, 147, 1140, 275, 105, 750] * 3,
        'avg_daily_usage': [200, 370, 82, 45, 28, 120, 58, 15, 150] * 3,
        'days_of_stock_left': [4.5, 5.1, 5.5, 3.7, 5.3, 9.5, 4.7, 7.0, 5.0] * 3,
        'lead_time_days': [5, 7, 14, 10, 8, 12, 6, 9, 11] * 3,
        'stock_status': ['CRITICAL', 'SAFE', 'CRITICAL', 'CRITICAL', 'SAFE', 'SAFE', 'CRITICAL', 'SAFE', 'CRITICAL'] * 3,
        'recommended_reorder_qty': [700, 0, 681, 285, 0, 0, 189, 0, 400] * 3,
        'external_risk_level': ['HIGH', 'HIGH', 'HIGH', 'MEDIUM', 'MEDIUM', 'MEDIUM', 'LOW', 'LOW', 'LOW'] * 3,
        'external_risk_type': ['OUTBREAK', 'OUTBREAK', 'OUTBREAK', 'FLOOD', 'FLOOD', 'FLOOD', 'SUPPLY_CHAIN', 'SUPPLY_CHAIN', 'SUPPLY_CHAIN'] * 3
    })
    
    # Sample transfer requests
    transfer_data = pd.DataFrame({
        'request_id': ['TR_001', 'TR_002', 'TR_003', 'TR_004'],
        'from_location': ['NGO_Center_B', 'Health_Center_C', 'Hospital_A', 'NGO_Center_B'],
        'to_location': ['Hospital_A', 'Hospital_A', 'Health_Center_C', 'Health_Center_C'],
        'item': ['Water_Purification_Tablets', 'First_Aid_Kits', 'Gloves_Nitrile', 'Cooking_Oil_5L'],
        'quantity': [200, 15, 500, 30],
        'status': ['PENDING', 'APPROVED', 'COMPLETED', 'PENDING'],
        'created_at': [datetime.now() - timedelta(hours=2), datetime.now() - timedelta(hours=6), 
                      datetime.now() - timedelta(days=1), datetime.now() - timedelta(hours=4)]
    })
    
    return inventory_data, transfer_data

def main():
    """Main dashboard application"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🏥 SmartStock Guardian+</h1>
        <p>AI-Powered Inventory Intelligence for Humanitarian Organizations</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    inventory_df, transfer_df = load_sample_data()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose Dashboard", [
        "📊 Overview Dashboard",
        "🔥 Inventory Heatmap", 
        "⚠️ Critical Alerts",
        "📦 Reorder Recommendations",
        "🔄 Transfer Management",
        "⚡ Risk Assessment",
        "🎯 Scenario Simulator",
        "🤝 Collaboration Hub"
    ])
    
    # Key metrics sidebar
    st.sidebar.markdown("### Key Metrics")
    
    critical_count = len(inventory_df[inventory_df['stock_status'] == 'CRITICAL'])
    warning_count = len(inventory_df[inventory_df['stock_status'] == 'WARNING'])
    safe_count = len(inventory_df[inventory_df['stock_status'] == 'SAFE'])
    
    st.sidebar.metric("Critical Items", critical_count, delta=-2)
    st.sidebar.metric("Warning Items", warning_count, delta=1)
    st.sidebar.metric("Safe Items", safe_count, delta=3)
    
    # Risk score calculation
    risk_score = (critical_count * 3 + warning_count * 1) / len(inventory_df) * 100
    st.sidebar.metric("Risk Score", f"{risk_score:.1f}%", delta=f"{-5.2:.1f}%")
    
    # Main content area
    if page == "📊 Overview Dashboard":
        render_overview_dashboard(inventory_df, transfer_df)
    elif page == "🔥 Inventory Heatmap":
        render_inventory_heatmap(inventory_df)
    elif page == "⚠️ Critical Alerts":
        render_alerts_dashboard(inventory_df)
    elif page == "📦 Reorder Recommendations":
        render_reorder_recommendations(inventory_df)
    elif page == "🔄 Transfer Management":
        render_transfer_management(inventory_df, transfer_df)
    elif page == "⚡ Risk Assessment":
        render_risk_overlay(inventory_df)
    elif page == "🎯 Scenario Simulator":
        render_scenario_simulator(inventory_df)
    elif page == "🤝 Collaboration Hub":
        render_collaboration_hub(inventory_df)

def render_overview_dashboard(inventory_df, transfer_df):
    """Render the main overview dashboard"""
    
    st.header("📊 System Overview")
    
    # Top-level metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Facilities", 
            inventory_df['location'].nunique(),
            help="Number of active inventory locations"
        )
    
    with col2:
        st.metric(
            "Item Types", 
            inventory_df['item'].nunique(),
            help="Unique items being tracked"
        )
    
    with col3:
        avg_days_left = inventory_df['days_of_stock_left'].mean()
        st.metric(
            "Avg Days Stock", 
            f"{avg_days_left:.1f}",
            delta=f"{avg_days_left - 7:.1f}",
            help="Average days of stock remaining"
        )
    
    with col4:
        pending_transfers = len(transfer_df[transfer_df['status'] == 'PENDING'])
        st.metric(
            "Pending Transfers", 
            pending_transfers,
            help="Transfer requests awaiting approval"
        )
    
    # Status distribution chart
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Stock Status Distribution")
        status_counts = inventory_df['stock_status'].value_counts()
        
        fig = px.pie(
            values=status_counts.values, 
            names=status_counts.index,
            color=status_counts.index,
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800', 
                'SAFE': '#4caf50'
            }
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Days of Stock Distribution")
        
        fig = px.histogram(
            inventory_df, 
            x='days_of_stock_left',
            nbins=20,
            color='stock_status',
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800', 
                'SAFE': '#4caf50'
            }
        )
        fig.update_layout(
            xaxis_title="Days of Stock Left",
            yaxis_title="Number of Items"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent activity
    st.subheader("Recent Transfer Activity")
    
    # Display recent transfers
    recent_transfers = transfer_df.sort_values('created_at', ascending=False).head(5)
    
    for _, transfer in recent_transfers.iterrows():
        status_color = {
            'PENDING': '🟡',
            'APPROVED': '🟢', 
            'COMPLETED': '✅',
            'REJECTED': '🔴'
        }
        
        st.markdown(f"""
        **{status_color.get(transfer['status'], '⚪')} {transfer['request_id']}** - 
        {transfer['quantity']} units of {transfer['item']} 
        from {transfer['from_location']} to {transfer['to_location']} 
        ({transfer['status']})
        """)
    
    # Critical items requiring immediate attention
    st.subheader("🚨 Items Requiring Immediate Attention")
    
    critical_items = inventory_df[
        inventory_df['stock_status'] == 'CRITICAL'
    ].sort_values('days_of_stock_left')
    
    if len(critical_items) > 0:
        for _, item in critical_items.head(5).iterrows():
            st.markdown(f"""
            <div class="critical-alert">
                <strong>{item['item']}</strong> at {item['location']}<br>
                Only {item['days_of_stock_left']:.1f} days left (Lead time: {item['lead_time_days']} days)<br>
                Recommended reorder: {item['recommended_reorder_qty']} units
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ No critical stock alerts at this time!")

if __name__ == "__main__":
    main()