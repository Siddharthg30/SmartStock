"""
Inventory Heatmap Component
Visual representation of stock status across locations and items
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

def render_inventory_heatmap(inventory_df):
    """Render interactive inventory status heatmap"""
    
    st.header("🔥 Inventory Status Heatmap")
    st.markdown("Visual overview of stock levels across all locations and items")
    
    # Filter controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_locations = st.multiselect(
            "Filter Locations",
            options=inventory_df['location'].unique(),
            default=inventory_df['location'].unique(),
            help="Select locations to display"
        )
    
    with col2:
        selected_items = st.multiselect(
            "Filter Items", 
            options=inventory_df['item'].unique(),
            default=inventory_df['item'].unique()[:10],  # Limit default selection
            help="Select items to display"
        )
    
    with col3:
        color_metric = st.selectbox(
            "Color By",
            options=['stock_status', 'days_of_stock_left', 'external_risk_level'],
            help="Choose the metric for color coding"
        )
    
    # Filter data
    filtered_df = inventory_df[
        (inventory_df['location'].isin(selected_locations)) &
        (inventory_df['item'].isin(selected_items))
    ]
    
    if len(filtered_df) == 0:
        st.warning("No data matches the selected filters. Please adjust your selection.")
        return
    
    # Create pivot table for heatmap
    if color_metric == 'stock_status':
        # Convert status to numeric for heatmap
        status_map = {'CRITICAL': 0, 'WARNING': 1, 'SAFE': 2}
        filtered_df['status_numeric'] = filtered_df['stock_status'].map(status_map)
        
        pivot_data = filtered_df.pivot_table(
            index='location', 
            columns='item', 
            values='status_numeric',
            aggfunc='mean'
        )
        
        # Create custom colorscale
        colorscale = [
            [0.0, '#f44336'],    # Critical - Red
            [0.5, '#ff9800'],    # Warning - Orange  
            [1.0, '#4caf50']     # Safe - Green
        ]
        
        # Custom hover text
        hover_text = []
        for i, location in enumerate(pivot_data.index):
            hover_row = []
            for j, item in enumerate(pivot_data.columns):
                status_val = pivot_data.iloc[i, j]
                if pd.isna(status_val):
                    hover_row.append("No data")
                else:
                    status_text = {0: 'CRITICAL', 1: 'WARNING', 2: 'SAFE'}[int(status_val)]
                    # Get additional details
                    item_data = filtered_df[
                        (filtered_df['location'] == location) & 
                        (filtered_df['item'] == item)
                    ]
                    if len(item_data) > 0:
                        days_left = item_data['days_of_stock_left'].iloc[0]
                        current_stock = item_data['current_stock'].iloc[0]
                        hover_row.append(
                            f"Location: {location}<br>"
                            f"Item: {item}<br>"
                            f"Status: {status_text}<br>"
                            f"Days Left: {days_left:.1f}<br>"
                            f"Current Stock: {current_stock}"
                        )
                    else:
                        hover_row.append(f"Status: {status_text}")
            hover_text.append(hover_row)
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale=colorscale,
            hovertemplate='%{text}<extra></extra>',
            text=hover_text,
            showscale=True,
            colorbar=dict(
                title="Stock Status",
                tickvals=[0, 1, 2],
                ticktext=['Critical', 'Warning', 'Safe']
            )
        ))
        
    elif color_metric == 'days_of_stock_left':
        pivot_data = filtered_df.pivot_table(
            index='location', 
            columns='item', 
            values='days_of_stock_left',
            aggfunc='mean'
        )
        
        fig = px.imshow(
            pivot_data,
            color_continuous_scale='RdYlGn',
            aspect='auto',
            title="Days of Stock Remaining"
        )
        
    else:  # external_risk_level
        risk_map = {'LOW': 0, 'MEDIUM': 1, 'HIGH': 2, 'NONE': -1}
        filtered_df['risk_numeric'] = filtered_df['external_risk_level'].map(risk_map)
        
        pivot_data = filtered_df.pivot_table(
            index='location', 
            columns='item', 
            values='risk_numeric',
            aggfunc='mean'
        )
        
        fig = px.imshow(
            pivot_data,
            color_continuous_scale='Reds',
            aspect='auto',
            title="External Risk Level"
        )
    
    # Update layout
    fig.update_layout(
        title=f"Inventory Heatmap - {color_metric.replace('_', ' ').title()}",
        xaxis_title="Items",
        yaxis_title="Locations",
        height=max(400, len(selected_locations) * 50),
        xaxis={'side': 'bottom'},
        font=dict(size=10)
    )
    
    # Rotate x-axis labels for better readability
    fig.update_xaxes(tickangle=45)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Status Summary")
        status_summary = filtered_df['stock_status'].value_counts()
        
        for status, count in status_summary.items():
            color = {'CRITICAL': '🔴', 'WARNING': '🟡', 'SAFE': '🟢'}
            st.metric(f"{color.get(status, '⚪')} {status}", count)
    
    with col2:
        st.subheader("Risk Distribution")
        risk_summary = filtered_df['external_risk_level'].value_counts()
        
        for risk, count in risk_summary.items():
            risk_color = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢', 'NONE': '⚪'}
            st.metric(f"{risk_color.get(risk, '⚪')} {risk} Risk", count)
    
    # Detailed data table
    with st.expander("📋 Detailed Data View"):
        # Add search functionality
        search_term = st.text_input("Search items or locations:", "")
        
        if search_term:
            mask = (
                filtered_df['item'].str.contains(search_term, case=False, na=False) |
                filtered_df['location'].str.contains(search_term, case=False, na=False)
            )
            display_df = filtered_df[mask]
        else:
            display_df = filtered_df
        
        # Format the display
        display_columns = [
            'location', 'item', 'stock_status', 'days_of_stock_left', 
            'current_stock', 'avg_daily_usage', 'recommended_reorder_qty',
            'external_risk_level', 'external_risk_type'
        ]
        
        st.dataframe(
            display_df[display_columns].sort_values(['stock_status', 'days_of_stock_left']),
            use_container_width=True,
            hide_index=True
        )
        
        # Export functionality
        csv = display_df[display_columns].to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"inventory_heatmap_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )