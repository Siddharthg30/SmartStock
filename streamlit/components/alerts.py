"""
Critical Alerts Dashboard Component
Real-time monitoring of critical and warning inventory levels
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def render_alerts_dashboard(inventory_df):
    """Render critical alerts and warnings dashboard"""
    
    st.header("⚠️ Critical Alerts Dashboard")
    st.markdown("Real-time monitoring of inventory items requiring immediate attention")
    
    # Alert summary metrics
    critical_items = inventory_df[inventory_df['stock_status'] == 'CRITICAL']
    warning_items = inventory_df[inventory_df['stock_status'] == 'WARNING']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🔴 Critical Alerts", 
            len(critical_items),
            delta=len(critical_items) - 5,  # Mock previous count
            help="Items below lead time threshold"
        )
    
    with col2:
        st.metric(
            "🟡 Warning Alerts", 
            len(warning_items),
            delta=len(warning_items) - 3,
            help="Items approaching critical levels"
        )
    
    with col3:
        if len(critical_items) > 0:
            min_days = critical_items['days_of_stock_left'].min()
            st.metric(
                "⏰ Most Urgent", 
                f"{min_days:.1f} days",
                delta=f"{min_days - 2:.1f}",
                help="Lowest days of stock remaining"
            )
        else:
            st.metric("⏰ Most Urgent", "N/A", help="No critical items")
    
    with col4:
        affected_locations = len(critical_items['location'].unique())
        st.metric(
            "🏥 Affected Facilities", 
            affected_locations,
            help="Locations with critical items"
        )
    
    # Priority alert list
    st.subheader("🚨 Priority Action Required")
    
    # Combine and sort alerts by urgency
    alert_items = pd.concat([critical_items, warning_items])
    alert_items = alert_items.sort_values(['stock_status', 'days_of_stock_left'])
    
    if len(alert_items) == 0:
        st.success("✅ No critical alerts at this time! All inventory levels are healthy.")
        return
    
    # Filter controls
    col1, col2 = st.columns(2)
    
    with col1:
        location_filter = st.multiselect(
            "Filter by Location",
            options=alert_items['location'].unique(),
            default=alert_items['location'].unique(),
            help="Select locations to monitor"
        )
    
    with col2:
        alert_type_filter = st.multiselect(
            "Alert Type",
            options=['CRITICAL', 'WARNING'],
            default=['CRITICAL', 'WARNING'],
            help="Select alert severity levels"
        )
    
    # Apply filters
    filtered_alerts = alert_items[
        (alert_items['location'].isin(location_filter)) &
        (alert_items['stock_status'].isin(alert_type_filter))
    ]
    
    # Alert cards
    for idx, (_, alert) in enumerate(filtered_alerts.iterrows()):
        urgency_score = calculate_urgency_score(alert)
        
        # Determine card styling
        if alert['stock_status'] == 'CRITICAL':
            card_class = "critical-alert"
            status_icon = "🔴"
            priority = "HIGH"
        else:
            card_class = "warning-alert" 
            status_icon = "🟡"
            priority = "MEDIUM"
        
        # Risk escalation indicator
        risk_indicator = ""
        if alert['external_risk_level'] == 'HIGH':
            risk_indicator = f" ⚡ {alert['external_risk_type']} RISK"
        
        st.markdown(f"""
        <div class="{card_class}">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{status_icon} {alert['item']} - {alert['location']}{risk_indicator}</h4>
                    <p><strong>Days Remaining:</strong> {alert['days_of_stock_left']:.1f} days 
                       (Lead time: {alert['lead_time_days']} days)</p>
                    <p><strong>Current Stock:</strong> {alert['current_stock']} units | 
                       <strong>Daily Usage:</strong> {alert['avg_daily_usage']:.1f} units</p>
                    <p><strong>Recommended Reorder:</strong> {alert['recommended_reorder_qty']} units</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 24px; font-weight: bold; color: #666;">
                        {priority}
                    </div>
                    <div style="font-size: 14px; color: #888;">
                        Urgency: {urgency_score:.1f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button(f"📦 Create Reorder", key=f"reorder_{idx}"):
                st.success(f"Reorder request created for {alert['recommended_reorder_qty']} units of {alert['item']}")
        
        with col2:
            if st.button(f"🔄 Request Transfer", key=f"transfer_{idx}"):
                st.info(f"Transfer request initiated for {alert['item']} to {alert['location']}")
        
        with col3:
            if st.button(f"📞 Notify Manager", key=f"notify_{idx}"):
                st.info(f"Alert notification sent for {alert['item']} at {alert['location']}")
        
        with col4:
            if st.button(f"⏰ Snooze Alert", key=f"snooze_{idx}"):
                st.warning(f"Alert snoozed for 4 hours")
        
        st.markdown("---")
    
    # Alert trends visualization
    st.subheader("📈 Alert Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Days of stock distribution
        fig_dist = px.histogram(
            filtered_alerts,
            x='days_of_stock_left',
            color='stock_status',
            nbins=15,
            title="Distribution of Days Remaining",
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800'
            }
        )
        fig_dist.update_layout(
            xaxis_title="Days of Stock Left",
            yaxis_title="Number of Items"
        )
        st.plotly_chart(fig_dist, use_container_width=True)
    
    with col2:
        # Alerts by location
        location_alerts = filtered_alerts.groupby(['location', 'stock_status']).size().reset_index(name='count')
        
        fig_location = px.bar(
            location_alerts,
            x='location',
            y='count',
            color='stock_status',
            title="Alerts by Location",
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800'
            }
        )
        fig_location.update_xaxes(tickangle=45)
        st.plotly_chart(fig_location, use_container_width=True)
    
    # Detailed alert table
    with st.expander("📋 Detailed Alert Data"):
        # Sort by urgency
        display_df = filtered_alerts.copy()
        display_df['urgency_score'] = display_df.apply(calculate_urgency_score, axis=1)
        display_df = display_df.sort_values('urgency_score', ascending=False)
        
        # Select relevant columns
        display_columns = [
            'location', 'item', 'stock_status', 'days_of_stock_left', 
            'current_stock', 'avg_daily_usage', 'lead_time_days',
            'recommended_reorder_qty', 'external_risk_level', 'urgency_score'
        ]
        
        st.dataframe(
            display_df[display_columns],
            use_container_width=True,
            hide_index=True
        )
        
        # Export alerts
        csv = display_df[display_columns].to_csv(index=False)
        st.download_button(
            label="📥 Export Alert Report",
            data=csv,
            file_name=f"critical_alerts_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
    
    # Alert configuration
    with st.expander("⚙️ Alert Settings"):
        st.subheader("Configure Alert Thresholds")
        
        col1, col2 = st.columns(2)
        
        with col1:
            critical_threshold = st.slider(
                "Critical Alert Threshold (days below lead time)",
                min_value=0,
                max_value=10,
                value=0,
                help="Trigger critical alert when days left < lead time + this value"
            )
        
        with col2:
            warning_threshold = st.slider(
                "Warning Alert Threshold (days below lead time)",
                min_value=1,
                max_value=15,
                value=3,
                help="Trigger warning alert when days left < lead time + this value"
            )
        
        st.info(f"Current settings: Critical < {critical_threshold} days, Warning < {warning_threshold} days beyond lead time")

def calculate_urgency_score(alert_row):
    """Calculate urgency score for prioritizing alerts"""
    base_score = 0
    
    # Stock status weight
    if alert_row['stock_status'] == 'CRITICAL':
        base_score += 10
    elif alert_row['stock_status'] == 'WARNING':
        base_score += 5
    
    # Days remaining factor (inverse relationship)
    days_factor = max(0, 10 - alert_row['days_of_stock_left'])
    base_score += days_factor
    
    # External risk escalation
    if alert_row['external_risk_level'] == 'HIGH':
        base_score += 5
    elif alert_row['external_risk_level'] == 'MEDIUM':
        base_score += 2
    
    # Usage velocity factor
    if alert_row['avg_daily_usage'] > 0:
        velocity_factor = min(5, alert_row['avg_daily_usage'] / 100)
        base_score += velocity_factor
    
    return round(base_score, 1)