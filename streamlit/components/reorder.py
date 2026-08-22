"""
Reorder Recommendations Component
Intelligent reorder quantity calculations and priority management
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

def render_reorder_recommendations(inventory_df):
    """Render reorder recommendations dashboard"""
    
    st.header("📦 Reorder Recommendations")
    st.markdown("AI-powered reorder quantity calculations with safety buffer optimization")
    
    # Filter items that need reordering
    reorder_items = inventory_df[inventory_df['recommended_reorder_qty'] > 0].copy()
    
    if len(reorder_items) == 0:
        st.success("✅ No items require reordering at this time!")
        st.info("All inventory levels are above recommended thresholds.")
        return
    
    # Calculate additional metrics
    reorder_items['total_cost_estimate'] = reorder_items['recommended_reorder_qty'] * np.random.uniform(10, 100, len(reorder_items))  # Mock unit costs
    reorder_items['priority_score'] = calculate_reorder_priority(reorder_items)
    reorder_items = reorder_items.sort_values('priority_score', ascending=False)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Items to Reorder",
            len(reorder_items),
            help="Total items requiring reorder"
        )
    
    with col2:
        total_units = reorder_items['recommended_reorder_qty'].sum()
        st.metric(
            "Total Units",
            f"{total_units:,}",
            help="Total units to be ordered"
        )
    
    with col3:
        total_cost = reorder_items['total_cost_estimate'].sum()
        st.metric(
            "Estimated Cost",
            f"${total_cost:,.0f}",
            help="Estimated total procurement cost"
        )
    
    with col4:
        urgent_count = len(reorder_items[reorder_items['stock_status'] == 'CRITICAL'])
        st.metric(
            "Urgent Orders",
            urgent_count,
            delta=urgent_count - 3,
            help="Critical items requiring immediate ordering"
        )
    
    # Reorder configuration
    st.subheader("⚙️ Reorder Parameters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        safety_buffer = st.slider(
            "Safety Buffer (days)",
            min_value=1,
            max_value=14,
            value=3,
            help="Additional days of stock beyond lead time"
        )
    
    with col2:
        batch_size_factor = st.slider(
            "Batch Size Factor",
            min_value=1.0,
            max_value=2.0,
            value=1.2,
            step=0.1,
            help="Multiplier for economic order quantities"
        )
    
    with col3:
        max_order_value = st.number_input(
            "Max Order Value ($)",
            min_value=1000,
            max_value=100000,
            value=25000,
            step=1000,
            help="Maximum value per order batch"
        )
    
    # Recalculate with user parameters
    reorder_items['adjusted_reorder_qty'] = calculate_adjusted_reorder_qty(
        reorder_items, safety_buffer, batch_size_factor
    )
    reorder_items['adjusted_cost'] = reorder_items['adjusted_reorder_qty'] * (reorder_items['total_cost_estimate'] / reorder_items['recommended_reorder_qty'])
    
    # Priority reorder list
    st.subheader("🎯 Priority Reorder List")
    
    # Filter controls
    col1, col2 = st.columns(2)
    
    with col1:
        location_filter = st.multiselect(
            "Filter by Location",
            options=reorder_items['location'].unique(),
            default=reorder_items['location'].unique(),
            help="Select locations for reorder planning"
        )
    
    with col2:
        priority_filter = st.selectbox(
            "Priority Level",
            options=['All', 'High Priority Only', 'Critical Only'],
            help="Filter by reorder priority"
        )
    
    # Apply filters
    filtered_reorders = reorder_items[reorder_items['location'].isin(location_filter)]
    
    if priority_filter == 'High Priority Only':
        filtered_reorders = filtered_reorders[filtered_reorders['priority_score'] >= 7]
    elif priority_filter == 'Critical Only':
        filtered_reorders = filtered_reorders[filtered_reorders['stock_status'] == 'CRITICAL']
    
    # Reorder cards with batch optimization
    current_batch_value = 0
    batch_number = 1
    
    st.markdown(f"### 📋 Batch {batch_number} (Target: ${max_order_value:,})")
    
    for idx, (_, item) in enumerate(filtered_reorders.iterrows()):
        # Check if we need a new batch
        if current_batch_value + item['adjusted_cost'] > max_order_value and current_batch_value > 0:
            batch_number += 1
            current_batch_value = 0
            st.markdown("---")
            st.markdown(f"### 📋 Batch {batch_number} (Target: ${max_order_value:,})")
        
        current_batch_value += item['adjusted_cost']
        
        # Priority indicator
        priority_color = get_priority_color(item['priority_score'])
        priority_text = get_priority_text(item['priority_score'])
        
        # Risk indicator
        risk_indicator = ""
        if item['external_risk_level'] == 'HIGH':
            risk_indicator = f" ⚡ {item['external_risk_type']}"
        
        st.markdown(f"""
        <div style="border: 2px solid {priority_color}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{item['item']} - {item['location']}{risk_indicator}</h4>
                    <p><strong>Current Stock:</strong> {item['current_stock']} units | 
                       <strong>Days Left:</strong> {item['days_of_stock_left']:.1f} days</p>
                    <p><strong>Recommended Qty:</strong> {item['recommended_reorder_qty']} → 
                       <strong>Adjusted Qty:</strong> {item['adjusted_reorder_qty']}</p>
                    <p><strong>Estimated Cost:</strong> ${item['adjusted_cost']:,.0f} | 
                       <strong>Lead Time:</strong> {item['lead_time_days']} days</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 18px; font-weight: bold; color: {priority_color};">
                        {priority_text}
                    </div>
                    <div style="font-size: 14px; color: #666;">
                        Score: {item['priority_score']:.1f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button(f"✅ Approve Order", key=f"approve_{idx}"):
                st.success(f"Order approved: {item['adjusted_reorder_qty']} units of {item['item']}")
        
        with col2:
            if st.button(f"✏️ Modify Qty", key=f"modify_{idx}"):
                new_qty = st.number_input(
                    f"New quantity for {item['item']}:",
                    min_value=0,
                    value=int(item['adjusted_reorder_qty']),
                    key=f"qty_{idx}"
                )
        
        with col3:
            if st.button(f"⏰ Schedule Later", key=f"schedule_{idx}"):
                st.info(f"Order scheduled for next batch")
        
        with col4:
            if st.button(f"❌ Skip Item", key=f"skip_{idx}"):
                st.warning(f"Item skipped from reorder list")
    
    # Batch summary
    st.markdown(f"**Batch {batch_number} Total: ${current_batch_value:,.0f}**")
    
    # Analytics and insights
    st.subheader("📊 Reorder Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Reorder quantity distribution
        fig_qty = px.histogram(
            filtered_reorders,
            x='adjusted_reorder_qty',
            nbins=20,
            title="Reorder Quantity Distribution",
            color='stock_status',
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800',
                'SAFE': '#4caf50'
            }
        )
        fig_qty.update_layout(
            xaxis_title="Reorder Quantity",
            yaxis_title="Number of Items"
        )
        st.plotly_chart(fig_qty, use_container_width=True)
    
    with col2:
        # Cost by location
        location_costs = filtered_reorders.groupby('location')['adjusted_cost'].sum().reset_index()
        
        fig_cost = px.bar(
            location_costs,
            x='location',
            y='adjusted_cost',
            title="Estimated Cost by Location"
        )
        fig_cost.update_layout(
            xaxis_title="Location",
            yaxis_title="Estimated Cost ($)"
        )
        fig_cost.update_xaxes(tickangle=45)
        st.plotly_chart(fig_cost, use_container_width=True)
    
    # Export functionality
    with st.expander("📥 Export Reorder Data"):
        export_columns = [
            'location', 'item', 'stock_status', 'current_stock', 'days_of_stock_left',
            'recommended_reorder_qty', 'adjusted_reorder_qty', 'adjusted_cost',
            'priority_score', 'lead_time_days', 'external_risk_level'
        ]
        
        # Generate purchase orders
        if st.button("📋 Generate Purchase Orders"):
            po_data = create_purchase_orders(filtered_reorders, max_order_value)
            st.success(f"Generated {len(po_data)} purchase orders")
            
            for i, po in enumerate(po_data, 1):
                st.markdown(f"**Purchase Order #{i:03d}**")
                st.dataframe(po, use_container_width=True, hide_index=True)
        
        # CSV export
        csv = filtered_reorders[export_columns].to_csv(index=False)
        st.download_button(
            label="📥 Download Reorder Report",
            data=csv,
            file_name=f"reorder_recommendations_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )

def calculate_reorder_priority(df):
    """Calculate priority score for reorder items"""
    priority_scores = []
    
    for _, row in df.iterrows():
        score = 0
        
        # Stock status weight
        if row['stock_status'] == 'CRITICAL':
            score += 10
        elif row['stock_status'] == 'WARNING':
            score += 6
        else:
            score += 3
        
        # Days remaining factor
        if row['days_of_stock_left'] < 2:
            score += 8
        elif row['days_of_stock_left'] < 5:
            score += 5
        elif row['days_of_stock_left'] < 10:
            score += 2
        
        # External risk factor
        if row['external_risk_level'] == 'HIGH':
            score += 4
        elif row['external_risk_level'] == 'MEDIUM':
            score += 2
        
        # Usage velocity
        if row['avg_daily_usage'] > 100:
            score += 3
        elif row['avg_daily_usage'] > 50:
            score += 2
        elif row['avg_daily_usage'] > 20:
            score += 1
        
        priority_scores.append(min(20, score))  # Cap at 20
    
    return priority_scores

def calculate_adjusted_reorder_qty(df, safety_buffer, batch_factor):
    """Calculate adjusted reorder quantities with user parameters"""
    adjusted_qtys = []
    
    for _, row in df.iterrows():
        base_qty = row['avg_daily_usage'] * (row['lead_time_days'] + safety_buffer)
        current_stock = row['current_stock']
        
        # Calculate net requirement
        net_requirement = max(0, base_qty - current_stock)
        
        # Apply batch factor
        adjusted_qty = int(net_requirement * batch_factor)
        
        # Minimum order quantity (10% of base calculation)
        min_qty = max(10, int(base_qty * 0.1))
        adjusted_qty = max(adjusted_qty, min_qty)
        
        adjusted_qtys.append(adjusted_qty)
    
    return adjusted_qtys

def get_priority_color(score):
    """Get color based on priority score"""
    if score >= 15:
        return '#f44336'  # Red
    elif score >= 10:
        return '#ff9800'  # Orange
    elif score >= 7:
        return '#ffc107'  # Yellow
    else:
        return '#4caf50'  # Green

def get_priority_text(score):
    """Get priority text based on score"""
    if score >= 15:
        return 'URGENT'
    elif score >= 10:
        return 'HIGH'
    elif score >= 7:
        return 'MEDIUM'
    else:
        return 'LOW'

def create_purchase_orders(df, max_value):
    """Create optimized purchase orders"""
    purchase_orders = []
    current_po = []
    current_value = 0
    
    for _, item in df.iterrows():
        item_cost = item['adjusted_cost']
        
        if current_value + item_cost > max_value and len(current_po) > 0:
            # Finalize current PO
            po_df = pd.DataFrame(current_po)
            po_df['PO_Total'] = po_df['Cost'].sum()
            purchase_orders.append(po_df)
            
            # Start new PO
            current_po = []
            current_value = 0
        
        current_po.append({
            'Item': item['item'],
            'Location': item['location'],
            'Quantity': item['adjusted_reorder_qty'],
            'Cost': item['adjusted_cost'],
            'Priority': get_priority_text(item['priority_score']),
            'Lead_Time': f"{item['lead_time_days']} days"
        })
        current_value += item_cost
    
    # Add final PO if exists
    if current_po:
        po_df = pd.DataFrame(current_po)
        po_df['PO_Total'] = po_df['Cost'].sum()
        purchase_orders.append(po_df)
    
    return purchase_orders