"""
Transfer Management Component
Collaborative inventory redistribution and request tracking
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

def render_transfer_management(inventory_df, transfer_df):
    """Render transfer management dashboard"""
    
    st.header("🔄 Transfer Management")
    st.markdown("Collaborative inventory redistribution to optimize stock levels across locations")
    
    # Transfer summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    pending_transfers = transfer_df[transfer_df['status'] == 'PENDING']
    approved_transfers = transfer_df[transfer_df['status'] == 'APPROVED']
    completed_transfers = transfer_df[transfer_df['status'] == 'COMPLETED']
    
    with col1:
        st.metric(
            "Pending Requests",
            len(pending_transfers),
            help="Transfer requests awaiting approval"
        )
    
    with col2:
        st.metric(
            "Approved Transfers",
            len(approved_transfers),
            help="Approved transfers in progress"
        )
    
    with col3:
        if len(pending_transfers) > 0:
            total_pending_qty = pending_transfers['quantity'].sum()
            st.metric(
                "Units in Transit",
                f"{total_pending_qty:,}",
                help="Total units in pending/approved transfers"
            )
        else:
            st.metric("Units in Transit", "0")
    
    with col4:
        completion_rate = len(completed_transfers) / len(transfer_df) * 100 if len(transfer_df) > 0 else 0
        st.metric(
            "Completion Rate",
            f"{completion_rate:.1f}%",
            help="Percentage of completed transfers"
        )
    
    # Tab navigation
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Active Requests", 
        "🎯 Smart Suggestions", 
        "📊 Transfer Analytics",
        "➕ Create Transfer"
    ])
    
    with tab1:
        render_active_requests(transfer_df)
    
    with tab2:
        render_smart_suggestions(inventory_df)
    
    with tab3:
        render_transfer_analytics(transfer_df, inventory_df)
    
    with tab4:
        render_create_transfer(inventory_df)

def render_active_requests(transfer_df):
    """Render active transfer requests management"""
    
    st.subheader("📋 Active Transfer Requests")
    
    if len(transfer_df) == 0:
        st.info("No transfer requests found.")
        return
    
    # Filter controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.multiselect(
            "Filter by Status",
            options=transfer_df['status'].unique(),
            default=['PENDING', 'APPROVED'],
            help="Select transfer statuses to display"
        )
    
    with col2:
        location_filter = st.multiselect(
            "Filter by Location",
            options=list(set(transfer_df['from_location'].unique()) | set(transfer_df['to_location'].unique())),
            default=list(set(transfer_df['from_location'].unique()) | set(transfer_df['to_location'].unique())),
            help="Filter by source or destination location"
        )
    
    with col3:
        date_range = st.selectbox(
            "Time Range",
            options=['All Time', 'Last 24 Hours', 'Last Week', 'Last Month'],
            help="Filter by request creation time"
        )
    
    # Apply filters
    filtered_transfers = transfer_df[transfer_df['status'].isin(status_filter)]
    filtered_transfers = filtered_transfers[
        (filtered_transfers['from_location'].isin(location_filter)) |
        (filtered_transfers['to_location'].isin(location_filter))
    ]
    
    # Date filtering
    if date_range == 'Last 24 Hours':
        cutoff = datetime.now() - timedelta(hours=24)
        filtered_transfers = filtered_transfers[filtered_transfers['created_at'] >= cutoff]
    elif date_range == 'Last Week':
        cutoff = datetime.now() - timedelta(days=7)
        filtered_transfers = filtered_transfers[filtered_transfers['created_at'] >= cutoff]
    elif date_range == 'Last Month':
        cutoff = datetime.now() - timedelta(days=30)
        filtered_transfers = filtered_transfers[filtered_transfers['created_at'] >= cutoff]
    
    # Display transfer requests
    for idx, (_, transfer) in enumerate(filtered_transfers.iterrows()):
        status_color = {
            'PENDING': '#ff9800',
            'APPROVED': '#2196f3',
            'COMPLETED': '#4caf50',
            'REJECTED': '#f44336'
        }
        
        status_icon = {
            'PENDING': '🟡',
            'APPROVED': '🔵',
            'COMPLETED': '✅',
            'REJECTED': '❌'
        }
        
        # Calculate time since creation
        time_diff = datetime.now() - transfer['created_at']
        if time_diff.days > 0:
            time_str = f"{time_diff.days} days ago"
        elif time_diff.seconds > 3600:
            time_str = f"{time_diff.seconds // 3600} hours ago"
        else:
            time_str = f"{time_diff.seconds // 60} minutes ago"
        
        st.markdown(f"""
        <div style="border: 2px solid {status_color[transfer['status']]}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{status_icon[transfer['status']]} {transfer['request_id']}</h4>
                    <p><strong>Transfer:</strong> {transfer['quantity']} units of {transfer['item']}</p>
                    <p><strong>From:</strong> {transfer['from_location']} → <strong>To:</strong> {transfer['to_location']}</p>
                    <p><strong>Created:</strong> {time_str}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 18px; font-weight: bold; color: {status_color[transfer['status']]};">
                        {transfer['status']}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons based on status
        if transfer['status'] == 'PENDING':
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button(f"✅ Approve", key=f"approve_transfer_{idx}"):
                    st.success(f"Transfer {transfer['request_id']} approved!")
            
            with col2:
                if st.button(f"❌ Reject", key=f"reject_transfer_{idx}"):
                    st.error(f"Transfer {transfer['request_id']} rejected!")
            
            with col3:
                if st.button(f"✏️ Modify", key=f"modify_transfer_{idx}"):
                    st.info("Modification interface would open here")
            
            with col4:
                if st.button(f"💬 Comment", key=f"comment_transfer_{idx}"):
                    comment = st.text_input(f"Add comment for {transfer['request_id']}:", key=f"comment_text_{idx}")
        
        elif transfer['status'] == 'APPROVED':
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"📦 Mark Shipped", key=f"ship_transfer_{idx}"):
                    st.info(f"Transfer {transfer['request_id']} marked as shipped!")
            
            with col2:
                if st.button(f"❌ Cancel", key=f"cancel_transfer_{idx}"):
                    st.warning(f"Transfer {transfer['request_id']} cancelled!")
        
        st.markdown("---")

def render_smart_suggestions(inventory_df):
    """Render AI-powered transfer suggestions"""
    
    st.subheader("🎯 Smart Transfer Suggestions")
    st.markdown("AI-powered recommendations based on stock levels and demand patterns")
    
    # Identify transfer opportunities
    critical_items = inventory_df[inventory_df['stock_status'] == 'CRITICAL']
    overstock_items = inventory_df[inventory_df['days_of_stock_left'] > 30]
    
    suggestions = []
    
    for _, critical in critical_items.iterrows():
        # Find potential donors with same item
        potential_donors = overstock_items[
            (overstock_items['item'] == critical['item']) &
            (overstock_items['location'] != critical['location'])
        ]
        
        for _, donor in potential_donors.iterrows():
            # Calculate optimal transfer quantity
            donor_excess = max(0, donor['current_stock'] - (donor['avg_daily_usage'] * 20))  # Keep 20 days supply
            recipient_need = critical['recommended_reorder_qty']
            
            transfer_qty = min(donor_excess, recipient_need, donor['current_stock'] * 0.3)  # Max 30% of donor stock
            
            if transfer_qty >= 10:  # Minimum viable transfer
                suggestions.append({
                    'item': critical['item'],
                    'from_location': donor['location'],
                    'to_location': critical['location'],
                    'suggested_qty': int(transfer_qty),
                    'donor_days_left': donor['days_of_stock_left'],
                    'recipient_days_left': critical['days_of_stock_left'],
                    'urgency_score': calculate_transfer_urgency(critical, donor),
                    'donor_excess': int(donor_excess),
                    'recipient_need': int(recipient_need)
                })
    
    if not suggestions:
        st.info("No transfer opportunities identified at this time.")
        return
    
    # Sort by urgency score
    suggestions_df = pd.DataFrame(suggestions).sort_values('urgency_score', ascending=False)
    
    st.markdown(f"**Found {len(suggestions_df)} transfer opportunities**")
    
    # Display suggestions
    for idx, suggestion in suggestions_df.iterrows():
        urgency_color = get_urgency_color(suggestion['urgency_score'])
        urgency_text = get_urgency_text(suggestion['urgency_score'])
        
        st.markdown(f"""
        <div style="border: 2px solid {urgency_color}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>🔄 {suggestion['item']}</h4>
                    <p><strong>From:</strong> {suggestion['from_location']} ({suggestion['donor_days_left']:.1f} days left) → 
                       <strong>To:</strong> {suggestion['to_location']} ({suggestion['recipient_days_left']:.1f} days left)</p>
                    <p><strong>Suggested Quantity:</strong> {suggestion['suggested_qty']} units</p>
                    <p><strong>Impact:</strong> Donor excess: {suggestion['donor_excess']}, Recipient need: {suggestion['recipient_need']}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 18px; font-weight: bold; color: {urgency_color};">
                        {urgency_text}
                    </div>
                    <div style="font-size: 14px; color: #666;">
                        Score: {suggestion['urgency_score']:.1f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(f"✅ Create Transfer", key=f"create_suggestion_{idx}"):
                st.success(f"Transfer request created: {suggestion['suggested_qty']} units of {suggestion['item']}")
        
        with col2:
            if st.button(f"✏️ Modify Quantity", key=f"modify_suggestion_{idx}"):
                new_qty = st.number_input(
                    f"Quantity for {suggestion['item']}:",
                    min_value=1,
                    max_value=suggestion['donor_excess'],
                    value=suggestion['suggested_qty'],
                    key=f"qty_suggestion_{idx}"
                )
        
        with col3:
            if st.button(f"❌ Dismiss", key=f"dismiss_suggestion_{idx}"):
                st.info("Suggestion dismissed")

def render_transfer_analytics(transfer_df, inventory_df):
    """Render transfer analytics and insights"""
    
    st.subheader("📊 Transfer Analytics")
    
    if len(transfer_df) == 0:
        st.info("No transfer data available for analysis.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Transfer status distribution
        status_counts = transfer_df['status'].value_counts()
        
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Transfer Status Distribution",
            color=status_counts.index,
            color_discrete_map={
                'PENDING': '#ff9800',
                'APPROVED': '#2196f3',
                'COMPLETED': '#4caf50',
                'REJECTED': '#f44336'
            }
        )
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col2:
        # Transfer volume by item
        item_volumes = transfer_df.groupby('item')['quantity'].sum().sort_values(ascending=False).head(10)
        
        fig_volume = px.bar(
            x=item_volumes.values,
            y=item_volumes.index,
            orientation='h',
            title="Top 10 Items by Transfer Volume"
        )
        fig_volume.update_layout(
            xaxis_title="Total Quantity Transferred",
            yaxis_title="Item"
        )
        st.plotly_chart(fig_volume, use_container_width=True)
    
    # Transfer network visualization
    st.subheader("🌐 Transfer Network")
    
    # Create network data
    network_data = transfer_df.groupby(['from_location', 'to_location']).agg({
        'quantity': 'sum',
        'request_id': 'count'
    }).reset_index()
    network_data.columns = ['from_location', 'to_location', 'total_quantity', 'transfer_count']
    
    # Create sankey diagram
    locations = list(set(network_data['from_location'].unique()) | set(network_data['to_location'].unique()))
    location_map = {loc: i for i, loc in enumerate(locations)}
    
    fig_network = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=locations,
            color="blue"
        ),
        link=dict(
            source=[location_map[row['from_location']] for _, row in network_data.iterrows()],
            target=[location_map[row['to_location']] for _, row in network_data.iterrows()],
            value=network_data['total_quantity'].tolist()
        )
    )])
    
    fig_network.update_layout(title_text="Transfer Flow Network", font_size=10)
    st.plotly_chart(fig_network, use_container_width=True)
    
    # Performance metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_processing_time = 2.5  # Mock data
        st.metric("Avg Processing Time", f"{avg_processing_time:.1f} days")
    
    with col2:
        success_rate = len(transfer_df[transfer_df['status'] == 'COMPLETED']) / len(transfer_df) * 100
        st.metric("Success Rate", f"{success_rate:.1f}%")
    
    with col3:
        total_units_transferred = transfer_df[transfer_df['status'] == 'COMPLETED']['quantity'].sum()
        st.metric("Total Units Transferred", f"{total_units_transferred:,}")

def render_create_transfer(inventory_df):
    """Render create new transfer interface"""
    
    st.subheader("➕ Create New Transfer Request")
    
    col1, col2 = st.columns(2)
    
    with col1:
        from_location = st.selectbox(
            "From Location",
            options=inventory_df['location'].unique(),
            help="Source location for the transfer"
        )
    
    with col2:
        to_location = st.selectbox(
            "To Location", 
            options=[loc for loc in inventory_df['location'].unique() if loc != from_location],
            help="Destination location for the transfer"
        )
    
    # Filter items available at from_location
    available_items = inventory_df[inventory_df['location'] == from_location]['item'].unique()
    
    selected_item = st.selectbox(
        "Item to Transfer",
        options=available_items,
        help="Select item to transfer"
    )
    
    # Show current stock levels
    if selected_item:
        from_stock = inventory_df[
            (inventory_df['location'] == from_location) & 
            (inventory_df['item'] == selected_item)
        ]['current_stock'].iloc[0]
        
        to_stock_data = inventory_df[
            (inventory_df['location'] == to_location) & 
            (inventory_df['item'] == selected_item)
        ]
        
        to_stock = to_stock_data['current_stock'].iloc[0] if len(to_stock_data) > 0 else 0
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"**{from_location}** current stock: {from_stock} units")
        
        with col2:
            st.info(f"**{to_location}** current stock: {to_stock} units")
        
        # Transfer quantity
        max_transfer = int(from_stock * 0.5)  # Max 50% of current stock
        
        transfer_qty = st.number_input(
            "Transfer Quantity",
            min_value=1,
            max_value=max_transfer,
            value=min(100, max_transfer),
            help=f"Maximum recommended: {max_transfer} units (50% of current stock)"
        )
        
        # Justification
        justification = st.text_area(
            "Justification",
            placeholder="Explain the reason for this transfer request...",
            help="Provide context for the transfer request"
        )
        
        # Priority level
        priority = st.selectbox(
            "Priority Level",
            options=['LOW', 'MEDIUM', 'HIGH', 'URGENT'],
            index=1,
            help="Set the priority level for this transfer"
        )
        
        # Create transfer button
        if st.button("🔄 Create Transfer Request", type="primary"):
            if justification.strip():
                # Generate request ID
                request_id = f"TR_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                
                st.success(f"""
                ✅ Transfer request created successfully!
                
                **Request ID:** {request_id}
                **Item:** {selected_item}
                **From:** {from_location} → **To:** {to_location}
                **Quantity:** {transfer_qty} units
                **Priority:** {priority}
                
                The request has been submitted for approval.
                """)
            else:
                st.error("Please provide a justification for the transfer request.")

def calculate_transfer_urgency(critical_item, donor_item):
    """Calculate urgency score for transfer suggestions"""
    score = 0
    
    # Recipient urgency (higher is more urgent)
    if critical_item['days_of_stock_left'] < 1:
        score += 10
    elif critical_item['days_of_stock_left'] < 3:
        score += 8
    elif critical_item['days_of_stock_left'] < 5:
        score += 5
    
    # Donor availability (more excess = higher score)
    if donor_item['days_of_stock_left'] > 60:
        score += 5
    elif donor_item['days_of_stock_left'] > 45:
        score += 3
    elif donor_item['days_of_stock_left'] > 30:
        score += 2
    
    # External risk factor
    if critical_item['external_risk_level'] == 'HIGH':
        score += 3
    elif critical_item['external_risk_level'] == 'MEDIUM':
        score += 1
    
    return min(20, score)

def get_urgency_color(score):
    """Get color based on urgency score"""
    if score >= 15:
        return '#f44336'  # Red
    elif score >= 10:
        return '#ff9800'  # Orange
    elif score >= 7:
        return '#ffc107'  # Yellow
    else:
        return '#4caf50'  # Green

def get_urgency_text(score):
    """Get urgency text based on score"""
    if score >= 15:
        return 'URGENT'
    elif score >= 10:
        return 'HIGH'
    elif score >= 7:
        return 'MEDIUM'
    else:
        return 'LOW'