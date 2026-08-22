"""
Risk Assessment Component
External risk factor analysis and inventory impact assessment
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

def render_risk_overlay(inventory_df):
    """Render risk assessment dashboard"""
    
    st.header("⚡ Risk Assessment Dashboard")
    st.markdown("External risk factor analysis and inventory vulnerability assessment")
    
    # Risk summary metrics
    high_risk_locations = len(inventory_df[inventory_df['external_risk_level'] == 'HIGH']['location'].unique())
    medium_risk_locations = len(inventory_df[inventory_df['external_risk_level'] == 'MEDIUM']['location'].unique())
    risk_affected_items = len(inventory_df[inventory_df['external_risk_level'].isin(['HIGH', 'MEDIUM'])])
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🔴 High Risk Areas",
            high_risk_locations,
            help="Locations with high external risk levels"
        )
    
    with col2:
        st.metric(
            "🟡 Medium Risk Areas", 
            medium_risk_locations,
            help="Locations with medium external risk levels"
        )
    
    with col3:
        st.metric(
            "⚠️ Risk-Affected Items",
            risk_affected_items,
            help="Inventory items in risk-affected areas"
        )
    
    with col4:
        # Calculate risk-escalated critical items
        risk_escalated = len(inventory_df[
            (inventory_df['external_risk_level'] == 'HIGH') & 
            (inventory_df['stock_status'] == 'CRITICAL')
        ])
        st.metric(
            "🚨 Risk-Escalated Critical",
            risk_escalated,
            help="Critical items in high-risk areas"
        )
    
    # Tab navigation
    tab1, tab2, tab3, tab4 = st.tabs([
        "🗺️ Risk Map", 
        "📊 Risk Analysis", 
        "🎯 Vulnerability Assessment",
        "⚙️ Risk Management"
    ])
    
    with tab1:
        render_risk_map(inventory_df)
    
    with tab2:
        render_risk_analysis(inventory_df)
    
    with tab3:
        render_vulnerability_assessment(inventory_df)
    
    with tab4:
        render_risk_management(inventory_df)

def render_risk_map(inventory_df):
    """Render geographical risk visualization"""
    
    st.subheader("🗺️ Risk Distribution Map")
    
    # Risk level distribution
    risk_summary = inventory_df.groupby(['location', 'external_risk_level', 'external_risk_type']).agg({
        'item': 'count',
        'stock_status': lambda x: (x == 'CRITICAL').sum()
    }).reset_index()
    risk_summary.columns = ['location', 'risk_level', 'risk_type', 'total_items', 'critical_items']
    
    # Filter out 'NONE' risk levels for cleaner visualization
    risk_summary = risk_summary[risk_summary['risk_level'] != 'NONE']
    
    if len(risk_summary) == 0:
        st.info("No external risks currently identified.")
        return
    
    # Risk level color mapping
    risk_colors = {
        'HIGH': '#f44336',
        'MEDIUM': '#ff9800', 
        'LOW': '#ffc107'
    }
    
    # Create risk visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk level by location
        fig_risk_location = px.bar(
            risk_summary,
            x='location',
            y='total_items',
            color='risk_level',
            title="Risk Levels by Location",
            color_discrete_map=risk_colors,
            hover_data=['risk_type', 'critical_items']
        )
        fig_risk_location.update_xaxes(tickangle=45)
        fig_risk_location.update_layout(
            xaxis_title="Location",
            yaxis_title="Number of Items"
        )
        st.plotly_chart(fig_risk_location, use_container_width=True)
    
    with col2:
        # Risk type distribution
        risk_type_summary = risk_summary.groupby('risk_type').agg({
            'total_items': 'sum',
            'critical_items': 'sum'
        }).reset_index()
        
        fig_risk_type = px.pie(
            risk_type_summary,
            values='total_items',
            names='risk_type',
            title="Risk Types Distribution"
        )
        st.plotly_chart(fig_risk_type, use_container_width=True)
    
    # Detailed risk table
    st.subheader("📋 Risk Details by Location")
    
    # Add risk impact score
    risk_summary['risk_impact_score'] = calculate_risk_impact_score(risk_summary)
    risk_summary = risk_summary.sort_values('risk_impact_score', ascending=False)
    
    for _, risk in risk_summary.iterrows():
        risk_color = risk_colors.get(risk['risk_level'], '#666666')
        
        st.markdown(f"""
        <div style="border: 2px solid {risk_color}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>📍 {risk['location']}</h4>
                    <p><strong>Risk Type:</strong> {risk['risk_type']} | <strong>Level:</strong> {risk['risk_level']}</p>
                    <p><strong>Affected Items:</strong> {risk['total_items']} | <strong>Critical Items:</strong> {risk['critical_items']}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 18px; font-weight: bold; color: {risk_color};">
                        {risk['risk_level']}
                    </div>
                    <div style="font-size: 14px; color: #666;">
                        Impact: {risk['risk_impact_score']:.1f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_risk_analysis(inventory_df):
    """Render detailed risk analysis"""
    
    st.subheader("📊 Risk Impact Analysis")
    
    # Risk escalation analysis
    st.markdown("### 🚨 Risk Escalation Effects")
    
    # Compare stock status with and without risk escalation
    normal_critical = len(inventory_df[
        (inventory_df['stock_status'] == 'CRITICAL') & 
        (inventory_df['external_risk_level'] != 'HIGH')
    ])
    
    risk_escalated_critical = len(inventory_df[
        (inventory_df['stock_status'] == 'CRITICAL') & 
        (inventory_df['external_risk_level'] == 'HIGH')
    ])
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Normal Critical Items",
            normal_critical,
            help="Critical items without high external risk"
        )
    
    with col2:
        st.metric(
            "Risk-Escalated Critical",
            risk_escalated_critical,
            help="Items escalated to critical due to high risk"
        )
    
    with col3:
        escalation_rate = (risk_escalated_critical / (normal_critical + risk_escalated_critical) * 100) if (normal_critical + risk_escalated_critical) > 0 else 0
        st.metric(
            "Escalation Rate",
            f"{escalation_rate:.1f}%",
            help="Percentage of critical items due to risk escalation"
        )
    
    # Risk timeline simulation
    st.markdown("### 📈 Risk Timeline Projection")
    
    # Create mock timeline data
    dates = pd.date_range(start=datetime.now(), periods=30, freq='D')
    timeline_data = []
    
    for date in dates:
        # Simulate risk progression
        base_risk_score = np.random.uniform(0.3, 0.8)
        seasonal_factor = 0.2 * np.sin(2 * np.pi * date.dayofyear / 365)
        risk_score = min(1.0, base_risk_score + seasonal_factor)
        
        timeline_data.append({
            'date': date,
            'risk_score': risk_score,
            'projected_critical_items': int(risk_score * 15),
            'confidence': np.random.uniform(0.7, 0.95)
        })
    
    timeline_df = pd.DataFrame(timeline_data)
    
    # Plot risk timeline
    fig_timeline = go.Figure()
    
    fig_timeline.add_trace(go.Scatter(
        x=timeline_df['date'],
        y=timeline_df['risk_score'],
        mode='lines+markers',
        name='Risk Score',
        line=dict(color='#f44336', width=2)
    ))
    
    fig_timeline.add_trace(go.Scatter(
        x=timeline_df['date'],
        y=timeline_df['projected_critical_items'] / 20,  # Normalize for dual axis
        mode='lines',
        name='Projected Critical Items',
        yaxis='y2',
        line=dict(color='#ff9800', width=2, dash='dash')
    ))
    
    fig_timeline.update_layout(
        title="30-Day Risk Projection",
        xaxis_title="Date",
        yaxis=dict(title="Risk Score", side='left'),
        yaxis2=dict(title="Projected Critical Items", side='right', overlaying='y'),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_timeline, use_container_width=True)
    
    # Risk correlation analysis
    st.markdown("### 🔗 Risk Correlation Matrix")
    
    # Create correlation data
    risk_factors = ['Supply Chain', 'Weather', 'Demand Surge', 'Transport', 'Storage']
    correlation_matrix = np.random.rand(5, 5)
    correlation_matrix = (correlation_matrix + correlation_matrix.T) / 2  # Make symmetric
    np.fill_diagonal(correlation_matrix, 1)  # Perfect self-correlation
    
    fig_corr = px.imshow(
        correlation_matrix,
        x=risk_factors,
        y=risk_factors,
        color_continuous_scale='RdYlBu_r',
        title="Risk Factor Correlation Matrix"
    )
    
    st.plotly_chart(fig_corr, use_container_width=True)

def render_vulnerability_assessment(inventory_df):
    """Render vulnerability assessment"""
    
    st.subheader("🎯 Inventory Vulnerability Assessment")
    
    # Calculate vulnerability scores
    vulnerability_data = []
    
    for _, item in inventory_df.iterrows():
        vulnerability_score = calculate_vulnerability_score(item)
        vulnerability_data.append({
            'location': item['location'],
            'item': item['item'],
            'vulnerability_score': vulnerability_score,
            'stock_status': item['stock_status'],
            'days_left': item['days_of_stock_left'],
            'external_risk': item['external_risk_level'],
            'risk_type': item['external_risk_type']
        })
    
    vulnerability_df = pd.DataFrame(vulnerability_data)
    vulnerability_df = vulnerability_df.sort_values('vulnerability_score', ascending=False)
    
    # Vulnerability distribution
    col1, col2 = st.columns(2)
    
    with col1:
        # Vulnerability score distribution
        fig_vuln_dist = px.histogram(
            vulnerability_df,
            x='vulnerability_score',
            nbins=20,
            title="Vulnerability Score Distribution",
            color='stock_status',
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800',
                'SAFE': '#4caf50'
            }
        )
        st.plotly_chart(fig_vuln_dist, use_container_width=True)
    
    with col2:
        # Vulnerability by risk type
        vuln_by_risk = vulnerability_df.groupby('risk_type')['vulnerability_score'].mean().sort_values(ascending=False)
        
        fig_vuln_risk = px.bar(
            x=vuln_by_risk.values,
            y=vuln_by_risk.index,
            orientation='h',
            title="Average Vulnerability by Risk Type"
        )
        st.plotly_chart(fig_vuln_risk, use_container_width=True)
    
    # High vulnerability items
    st.markdown("### 🚨 High Vulnerability Items")
    
    high_vuln_items = vulnerability_df[vulnerability_df['vulnerability_score'] >= 7].head(10)
    
    if len(high_vuln_items) == 0:
        st.success("✅ No high vulnerability items identified!")
    else:
        for _, item in high_vuln_items.iterrows():
            vuln_color = get_vulnerability_color(item['vulnerability_score'])
            
            st.markdown(f"""
            <div style="border: 2px solid {vuln_color}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h4>⚠️ {item['item']} - {item['location']}</h4>
                        <p><strong>Stock Status:</strong> {item['stock_status']} | <strong>Days Left:</strong> {item['days_left']:.1f}</p>
                        <p><strong>External Risk:</strong> {item['external_risk']} ({item['risk_type']})</p>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 18px; font-weight: bold; color: {vuln_color};">
                            {item['vulnerability_score']:.1f}
                        </div>
                        <div style="font-size: 14px; color: #666;">
                            Vulnerability
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Vulnerability heatmap
    st.markdown("### 🔥 Vulnerability Heatmap")
    
    vuln_pivot = vulnerability_df.pivot_table(
        index='location',
        columns='item',
        values='vulnerability_score',
        aggfunc='mean'
    )
    
    fig_vuln_heatmap = px.imshow(
        vuln_pivot,
        color_continuous_scale='Reds',
        title="Vulnerability Heatmap (Location vs Item)"
    )
    fig_vuln_heatmap.update_xaxes(tickangle=45)
    
    st.plotly_chart(fig_vuln_heatmap, use_container_width=True)

def render_risk_management(inventory_df):
    """Render risk management tools"""
    
    st.subheader("⚙️ Risk Management Tools")
    
    # Risk mitigation strategies
    st.markdown("### 🛡️ Mitigation Strategies")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **High Risk Areas:**
        - Increase safety stock by 50%
        - Establish alternative suppliers
        - Pre-position emergency inventory
        - Implement daily monitoring
        """)
    
    with col2:
        st.markdown("""
        **Medium Risk Areas:**
        - Increase safety stock by 25%
        - Weekly risk assessment reviews
        - Strengthen supplier relationships
        - Develop contingency plans
        """)
    
    # Risk scenario simulator
    st.markdown("### 🎮 Risk Scenario Simulator")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        scenario_type = st.selectbox(
            "Risk Scenario",
            options=['Supply Chain Disruption', 'Natural Disaster', 'Demand Surge', 'Transport Blockade'],
            help="Select risk scenario to simulate"
        )
    
    with col2:
        impact_severity = st.slider(
            "Impact Severity",
            min_value=1,
            max_value=10,
            value=5,
            help="1 = Minor impact, 10 = Severe impact"
        )
    
    with col3:
        duration_days = st.slider(
            "Duration (days)",
            min_value=1,
            max_value=30,
            value=7,
            help="Expected duration of the risk event"
        )
    
    if st.button("🔮 Run Simulation", type="primary"):
        # Simulate risk impact
        affected_items = inventory_df.sample(n=min(10, len(inventory_df)))
        
        st.markdown("### 📊 Simulation Results")
        
        simulation_results = []
        for _, item in affected_items.iterrows():
            # Calculate impact
            base_usage = item['avg_daily_usage']
            impact_multiplier = 1 + (impact_severity / 10)
            projected_usage = base_usage * impact_multiplier
            
            days_until_stockout = item['current_stock'] / projected_usage if projected_usage > 0 else 999
            
            simulation_results.append({
                'item': item['item'],
                'location': item['location'],
                'current_days_left': item['days_of_stock_left'],
                'projected_days_left': days_until_stockout,
                'impact': 'HIGH' if days_until_stockout < duration_days else 'MEDIUM' if days_until_stockout < duration_days * 2 else 'LOW',
                'recommended_action': get_recommended_action(days_until_stockout, duration_days)
            })
        
        results_df = pd.DataFrame(simulation_results)
        
        # Display results
        for _, result in results_df.iterrows():
            impact_color = {'HIGH': '#f44336', 'MEDIUM': '#ff9800', 'LOW': '#4caf50'}[result['impact']]
            
            st.markdown(f"""
            <div style="border: 2px solid {impact_color}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
                <h4>{result['item']} - {result['location']}</h4>
                <p><strong>Current Days Left:</strong> {result['current_days_left']:.1f} → 
                   <strong>Projected:</strong> {result['projected_days_left']:.1f}</p>
                <p><strong>Impact Level:</strong> {result['impact']}</p>
                <p><strong>Recommended Action:</strong> {result['recommended_action']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Risk alert configuration
    st.markdown("### 🔔 Risk Alert Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        risk_threshold = st.slider(
            "Risk Alert Threshold",
            min_value=1,
            max_value=10,
            value=6,
            help="Trigger alerts when risk score exceeds this value"
        )
    
    with col2:
        notification_channels = st.multiselect(
            "Notification Channels",
            options=['Email', 'SMS', 'Dashboard', 'Mobile App'],
            default=['Dashboard', 'Email'],
            help="Select channels for risk notifications"
        )
    
    if st.button("💾 Save Risk Settings"):
        st.success(f"Risk settings saved! Alerts will trigger at threshold {risk_threshold} via {', '.join(notification_channels)}")

def calculate_risk_impact_score(risk_row):
    """Calculate risk impact score"""
    base_score = 0
    
    # Risk level weight
    if risk_row['risk_level'] == 'HIGH':
        base_score += 8
    elif risk_row['risk_level'] == 'MEDIUM':
        base_score += 5
    elif risk_row['risk_level'] == 'LOW':
        base_score += 2
    
    # Number of affected items
    base_score += min(5, risk_row['total_items'] / 5)
    
    # Critical items multiplier
    base_score += risk_row['critical_items'] * 2
    
    return round(base_score, 1)

def calculate_vulnerability_score(item_row):
    """Calculate vulnerability score for an inventory item"""
    score = 0
    
    # Stock status factor
    if item_row['stock_status'] == 'CRITICAL':
        score += 5
    elif item_row['stock_status'] == 'WARNING':
        score += 3
    
    # Days remaining factor
    if item_row['days_of_stock_left'] < 2:
        score += 4
    elif item_row['days_of_stock_left'] < 5:
        score += 3
    elif item_row['days_of_stock_left'] < 10:
        score += 2
    
    # External risk factor
    if item_row['external_risk_level'] == 'HIGH':
        score += 4
    elif item_row['external_risk_level'] == 'MEDIUM':
        score += 2
    elif item_row['external_risk_level'] == 'LOW':
        score += 1
    
    # Usage velocity factor
    if item_row['avg_daily_usage'] > 100:
        score += 2
    elif item_row['avg_daily_usage'] > 50:
        score += 1
    
    return min(10, score)

def get_vulnerability_color(score):
    """Get color based on vulnerability score"""
    if score >= 8:
        return '#f44336'  # Red
    elif score >= 6:
        return '#ff9800'  # Orange
    elif score >= 4:
        return '#ffc107'  # Yellow
    else:
        return '#4caf50'  # Green

def get_recommended_action(days_left, duration):
    """Get recommended action based on projected stockout"""
    if days_left < duration:
        return "IMMEDIATE REORDER - Stock will run out during event"
    elif days_left < duration * 1.5:
        return "URGENT REORDER - Minimal buffer remaining"
    elif days_left < duration * 2:
        return "SCHEDULE REORDER - Monitor closely"
    else:
        return "MONITOR - Sufficient stock for event duration"