"""
Collaboration Hub Component
Zero-trust data sharing and inter-organizational coordination
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

def render_collaboration_hub(inventory_df):
    """Render collaboration and data sharing dashboard"""
    
    st.header("🤝 Collaboration Hub")
    st.markdown("Zero-trust data sharing and inter-organizational coordination")
    
    # Collaboration metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        partner_orgs = 5  # Mock data
        st.metric(
            "Partner Organizations",
            partner_orgs,
            help="Connected humanitarian organizations"
        )
    
    with col2:
        shared_alerts = len(inventory_df[inventory_df['stock_status'].isin(['CRITICAL', 'WARNING'])])
        st.metric(
            "Shared Alerts",
            shared_alerts,
            help="Critical alerts visible to partners"
        )
    
    with col3:
        coordination_requests = 12  # Mock data
        st.metric(
            "Active Coordination",
            coordination_requests,
            help="Active coordination requests"
        )
    
    with col4:
        privacy_score = 95.2  # Mock data
        st.metric(
            "Privacy Score",
            f"{privacy_score:.1f}%",
            help="Data privacy compliance score"
        )
    
    # Tab navigation
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌐 Network Overview",
        "📊 Shared Intelligence", 
        "🔒 Privacy Controls",
        "📞 Coordination Center"
    ])
    
    with tab1:
        render_network_overview(inventory_df)
    
    with tab2:
        render_shared_intelligence(inventory_df)
    
    with tab3:
        render_privacy_controls(inventory_df)
    
    with tab4:
        render_coordination_center(inventory_df)

def render_network_overview(inventory_df):
    """Render network overview and partner status"""
    
    st.subheader("🌐 Partner Network Overview")
    
    # Mock partner data
    partners = [
        {
            'organization': 'Red Cross Regional',
            'type': 'NGO',
            'status': 'ACTIVE',
            'shared_locations': 3,
            'last_sync': datetime.now() - timedelta(minutes=15),
            'trust_level': 'HIGH',
            'data_sharing': 'BIDIRECTIONAL'
        },
        {
            'organization': 'WHO Emergency Response',
            'type': 'International',
            'status': 'ACTIVE',
            'shared_locations': 2,
            'last_sync': datetime.now() - timedelta(hours=2),
            'trust_level': 'HIGH',
            'data_sharing': 'RECEIVE_ONLY'
        },
        {
            'organization': 'Local Health Ministry',
            'type': 'Government',
            'status': 'ACTIVE',
            'shared_locations': 4,
            'last_sync': datetime.now() - timedelta(minutes=30),
            'trust_level': 'MEDIUM',
            'data_sharing': 'SEND_ONLY'
        },
        {
            'organization': 'Doctors Without Borders',
            'type': 'NGO',
            'status': 'PENDING',
            'shared_locations': 0,
            'last_sync': None,
            'trust_level': 'PENDING',
            'data_sharing': 'NONE'
        },
        {
            'organization': 'UNICEF Supply Division',
            'type': 'International',
            'status': 'INACTIVE',
            'shared_locations': 1,
            'last_sync': datetime.now() - timedelta(days=3),
            'trust_level': 'HIGH',
            'data_sharing': 'BIDIRECTIONAL'
        }
    ]
    
    partners_df = pd.DataFrame(partners)
    
    # Partner status visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Partner status distribution
        status_counts = partners_df['status'].value_counts()
        
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Partner Status Distribution",
            color=status_counts.index,
            color_discrete_map={
                'ACTIVE': '#4caf50',
                'PENDING': '#ff9800',
                'INACTIVE': '#f44336'
            }
        )
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col2:
        # Data sharing types
        sharing_counts = partners_df['data_sharing'].value_counts()
        
        fig_sharing = px.bar(
            x=sharing_counts.index,
            y=sharing_counts.values,
            title="Data Sharing Arrangements",
            color=sharing_counts.values,
            color_continuous_scale='Blues'
        )
        fig_sharing.update_xaxes(tickangle=45)
        st.plotly_chart(fig_sharing, use_container_width=True)
    
    # Partner details
    st.subheader("📋 Partner Organizations")
    
    for _, partner in partners_df.iterrows():
        status_color = {
            'ACTIVE': '#4caf50',
            'PENDING': '#ff9800',
            'INACTIVE': '#f44336'
        }
        
        trust_color = {
            'HIGH': '#4caf50',
            'MEDIUM': '#ff9800',
            'LOW': '#f44336',
            'PENDING': '#9e9e9e'
        }
        
        # Format last sync
        if partner['last_sync']:
            time_diff = datetime.now() - partner['last_sync']
            if time_diff.days > 0:
                sync_text = f"{time_diff.days} days ago"
            elif time_diff.seconds > 3600:
                sync_text = f"{time_diff.seconds // 3600} hours ago"
            else:
                sync_text = f"{time_diff.seconds // 60} minutes ago"
        else:
            sync_text = "Never"
        
        st.markdown(f"""
        <div style="border: 2px solid {status_color[partner['status']]}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{partner['organization']}</h4>
                    <p><strong>Type:</strong> {partner['type']} | <strong>Shared Locations:</strong> {partner['shared_locations']}</p>
                    <p><strong>Data Sharing:</strong> {partner['data_sharing']} | <strong>Last Sync:</strong> {sync_text}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 16px; font-weight: bold; color: {status_color[partner['status']]};">
                        {partner['status']}
                    </div>
                    <div style="font-size: 14px; color: {trust_color[partner['trust_level']]};">
                        Trust: {partner['trust_level']}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons based on status
        if partner['status'] == 'PENDING':
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button(f"✅ Approve", key=f"approve_{partner['organization']}"):
                    st.success(f"Partnership with {partner['organization']} approved!")
            
            with col2:
                if st.button(f"❌ Reject", key=f"reject_{partner['organization']}"):
                    st.error(f"Partnership with {partner['organization']} rejected!")
            
            with col3:
                if st.button(f"📋 Review", key=f"review_{partner['organization']}"):
                    st.info("Partnership review interface would open here")
        
        elif partner['status'] == 'ACTIVE':
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button(f"⚙️ Configure", key=f"config_{partner['organization']}"):
                    st.info("Configuration interface would open here")
            
            with col2:
                if st.button(f"📊 View Shared Data", key=f"data_{partner['organization']}"):
                    st.info("Shared data view would open here")
            
            with col3:
                if st.button(f"⏸️ Suspend", key=f"suspend_{partner['organization']}"):
                    st.warning(f"Partnership with {partner['organization']} suspended!")

def render_shared_intelligence(inventory_df):
    """Render shared intelligence dashboard"""
    
    st.subheader("📊 Shared Intelligence Dashboard")
    st.markdown("Aggregated insights from partner network (privacy-preserving)")
    
    # Generate mock regional data
    regional_data = generate_mock_regional_data()
    
    # Regional overview
    col1, col2 = st.columns(2)
    
    with col1:
        # Regional risk levels
        fig_regional_risk = px.bar(
            regional_data,
            x='region',
            y='risk_score',
            color='risk_level',
            title="Regional Risk Assessment",
            color_discrete_map={
                'HIGH': '#f44336',
                'MEDIUM': '#ff9800',
                'LOW': '#4caf50'
            }
        )
        st.plotly_chart(fig_regional_risk, use_container_width=True)
    
    with col2:
        # Supply availability
        fig_supply = px.scatter(
            regional_data,
            x='critical_items',
            y='surplus_available',
            size='total_facilities',
            color='region',
            title="Supply vs Demand by Region",
            hover_data=['region', 'risk_level']
        )
        st.plotly_chart(fig_supply, use_container_width=True)
    
    # Shared alerts feed
    st.subheader("🚨 Regional Alert Feed")
    
    # Mock alert feed
    shared_alerts = [
        {
            'timestamp': datetime.now() - timedelta(minutes=5),
            'source': 'Red Cross Regional',
            'alert_type': 'CRITICAL_SHORTAGE',
            'item_category': 'Medical Supplies',
            'region': 'North District',
            'severity': 'HIGH',
            'message': 'Critical shortage of surgical masks reported in 3 facilities'
        },
        {
            'timestamp': datetime.now() - timedelta(minutes=15),
            'source': 'WHO Emergency Response',
            'alert_type': 'SUPPLY_DISRUPTION',
            'item_category': 'Pharmaceuticals',
            'region': 'Central Region',
            'severity': 'MEDIUM',
            'message': 'Supply chain disruption affecting antibiotic deliveries'
        },
        {
            'timestamp': datetime.now() - timedelta(hours=1),
            'source': 'Local Health Ministry',
            'alert_type': 'DEMAND_SURGE',
            'item_category': 'Emergency Supplies',
            'region': 'South District',
            'severity': 'HIGH',
            'message': 'Unexpected demand surge following weather event'
        },
        {
            'timestamp': datetime.now() - timedelta(hours=2),
            'source': 'UNICEF Supply Division',
            'alert_type': 'COORDINATION_REQUEST',
            'item_category': 'Nutrition Supplies',
            'region': 'East Region',
            'severity': 'MEDIUM',
            'message': 'Coordination needed for nutrition supply redistribution'
        }
    ]
    
    for alert in shared_alerts:
        severity_color = {
            'HIGH': '#f44336',
            'MEDIUM': '#ff9800',
            'LOW': '#4caf50'
        }
        
        time_diff = datetime.now() - alert['timestamp']
        if time_diff.days > 0:
            time_str = f"{time_diff.days} days ago"
        elif time_diff.seconds > 3600:
            time_str = f"{time_diff.seconds // 3600} hours ago"
        else:
            time_str = f"{time_diff.seconds // 60} minutes ago"
        
        st.markdown(f"""
        <div style="border-left: 4px solid {severity_color[alert['severity']]}; padding: 1rem; margin: 0.5rem 0; background: #f9f9f9;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h5>{alert['alert_type'].replace('_', ' ').title()}</h5>
                    <p><strong>Source:</strong> {alert['source']} | <strong>Region:</strong> {alert['region']}</p>
                    <p><strong>Category:</strong> {alert['item_category']}</p>
                    <p>{alert['message']}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 14px; font-weight: bold; color: {severity_color[alert['severity']]};">
                        {alert['severity']}
                    </div>
                    <div style="font-size: 12px; color: #666;">
                        {time_str}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Coordination opportunities
    st.subheader("🤝 Coordination Opportunities")
    
    coordination_opps = [
        {
            'opportunity_type': 'SURPLUS_MATCHING',
            'description': 'Red Cross Regional has surplus surgical masks, WHO Emergency Response needs them',
            'potential_impact': 'HIGH',
            'estimated_units': 5000,
            'coordination_effort': 'LOW'
        },
        {
            'opportunity_type': 'JOINT_PROCUREMENT',
            'description': 'Multiple organizations need antibiotics - joint procurement opportunity',
            'potential_impact': 'MEDIUM',
            'estimated_savings': '$15,000',
            'coordination_effort': 'MEDIUM'
        },
        {
            'opportunity_type': 'LOGISTICS_SHARING',
            'description': 'Shared transport to East Region could reduce costs by 40%',
            'potential_impact': 'MEDIUM',
            'estimated_savings': '$8,000',
            'coordination_effort': 'HIGH'
        }
    ]
    
    for opp in coordination_opps:
        impact_color = {
            'HIGH': '#4caf50',
            'MEDIUM': '#ff9800',
            'LOW': '#f44336'
        }
        
        st.markdown(f"""
        <div style="border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h5>{opp['opportunity_type'].replace('_', ' ').title()}</h5>
                    <p>{opp['description']}</p>
                    <p><strong>Coordination Effort:</strong> {opp['coordination_effort']}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 16px; font-weight: bold; color: {impact_color[opp['potential_impact']]};">
                        {opp['potential_impact']} IMPACT
                    </div>
                    <button style="background: #1976d2; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer;">
                        Initiate
                    </button>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_privacy_controls(inventory_df):
    """Render privacy and security controls"""
    
    st.subheader("🔒 Privacy & Security Controls")
    st.markdown("Zero-trust data sharing with granular privacy controls")
    
    # Privacy settings
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🛡️ Data Sharing Levels")
        
        sharing_level = st.selectbox(
            "Default Sharing Level",
            options=['NONE', 'STATUS_ONLY', 'AGGREGATED', 'DETAILED'],
            index=1,
            help="Default level of data shared with partners"
        )
        
        st.markdown("""
        **Sharing Levels:**
        - **NONE**: No data shared
        - **STATUS_ONLY**: Only stock status (Safe/Warning/Critical)
        - **AGGREGATED**: Regional summaries without specific quantities
        - **DETAILED**: Full inventory data (requires high trust)
        """)
    
    with col2:
        st.markdown("### 🎯 Granular Controls")
        
        # Item category controls
        item_categories = ['Medical Supplies', 'Food & Nutrition', 'Emergency Equipment', 'Pharmaceuticals']
        
        for category in item_categories:
            col_a, col_b = st.columns([3, 1])
            
            with col_a:
                st.text(category)
            
            with col_b:
                sharing_enabled = st.checkbox("Share", key=f"share_{category}", value=True)
    
    # Access control matrix
    st.subheader("👥 Partner Access Matrix")
    
    # Mock access matrix
    partners = ['Red Cross Regional', 'WHO Emergency', 'Health Ministry', 'UNICEF Supply']
    data_types = ['Stock Status', 'Quantities', 'Locations', 'Forecasts', 'Alerts']
    
    access_matrix = pd.DataFrame(
        np.random.choice(['✅', '❌', '⚠️'], size=(len(partners), len(data_types))),
        index=partners,
        columns=data_types
    )
    
    # Style the matrix
    def style_access_matrix(val):
        if val == '✅':
            return 'background-color: #e8f5e8'
        elif val == '❌':
            return 'background-color: #ffebee'
        else:
            return 'background-color: #fff3e0'
    
    styled_matrix = access_matrix.style.applymap(style_access_matrix)
    st.dataframe(styled_matrix, use_container_width=True)
    
    st.markdown("""
    **Legend:**
    - ✅ Full Access
    - ⚠️ Limited Access
    - ❌ No Access
    """)
    
    # Privacy audit log
    st.subheader("📋 Privacy Audit Log")
    
    audit_events = [
        {
            'timestamp': datetime.now() - timedelta(minutes=10),
            'event': 'DATA_ACCESS',
            'partner': 'Red Cross Regional',
            'data_type': 'Stock Status',
            'result': 'GRANTED',
            'reason': 'Active partnership with HIGH trust level'
        },
        {
            'timestamp': datetime.now() - timedelta(minutes=25),
            'event': 'DATA_REQUEST',
            'partner': 'WHO Emergency',
            'data_type': 'Detailed Quantities',
            'result': 'DENIED',
            'reason': 'Insufficient trust level for detailed data'
        },
        {
            'timestamp': datetime.now() - timedelta(hours=1),
            'event': 'SHARING_MODIFIED',
            'partner': 'Health Ministry',
            'data_type': 'Locations',
            'result': 'UPDATED',
            'reason': 'Trust level upgraded to MEDIUM'
        }
    ]
    
    for event in audit_events:
        result_color = {
            'GRANTED': '#4caf50',
            'DENIED': '#f44336',
            'UPDATED': '#2196f3'
        }
        
        time_diff = datetime.now() - event['timestamp']
        time_str = f"{time_diff.seconds // 60} minutes ago"
        
        st.markdown(f"""
        <div style="border-left: 4px solid {result_color[event['result']]}; padding: 0.5rem; margin: 0.25rem 0; background: #f9f9f9;">
            <strong>{event['event']}</strong> - {event['partner']} - {event['data_type']}
            <br><span style="color: {result_color[event['result']]}; font-weight: bold;">{event['result']}</span>
            <br><small>{event['reason']} ({time_str})</small>
        </div>
        """, unsafe_allow_html=True)

def render_coordination_center(inventory_df):
    """Render coordination center"""
    
    st.subheader("📞 Coordination Center")
    st.markdown("Real-time coordination and communication hub")
    
    # Active coordination requests
    st.markdown("### 🔄 Active Coordination Requests")
    
    coord_requests = [
        {
            'request_id': 'COORD_001',
            'type': 'EMERGENCY_SUPPLY',
            'requester': 'Local Health Ministry',
            'item': 'Surgical Masks',
            'quantity': 10000,
            'urgency': 'HIGH',
            'responses': 2,
            'status': 'OPEN',
            'created': datetime.now() - timedelta(hours=2)
        },
        {
            'request_id': 'COORD_002',
            'type': 'TRANSPORT_SHARING',
            'requester': 'Red Cross Regional',
            'item': 'Mixed Supplies',
            'quantity': 'N/A',
            'urgency': 'MEDIUM',
            'responses': 1,
            'status': 'PENDING',
            'created': datetime.now() - timedelta(hours=6)
        },
        {
            'request_id': 'COORD_003',
            'type': 'JOINT_PROCUREMENT',
            'requester': 'WHO Emergency',
            'item': 'Antibiotics',
            'quantity': 5000,
            'urgency': 'LOW',
            'responses': 3,
            'status': 'COORDINATING',
            'created': datetime.now() - timedelta(days=1)
        }
    ]
    
    for req in coord_requests:
        urgency_color = {
            'HIGH': '#f44336',
            'MEDIUM': '#ff9800',
            'LOW': '#4caf50'
        }
        
        status_color = {
            'OPEN': '#2196f3',
            'PENDING': '#ff9800',
            'COORDINATING': '#9c27b0',
            'COMPLETED': '#4caf50'
        }
        
        time_diff = datetime.now() - req['created']
        if time_diff.days > 0:
            time_str = f"{time_diff.days} days ago"
        else:
            time_str = f"{time_diff.seconds // 3600} hours ago"
        
        st.markdown(f"""
        <div style="border: 2px solid {status_color[req['status']]}; border-radius: 8px; padding: 1rem; margin: 0.5rem 0; background: white;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{req['request_id']} - {req['type'].replace('_', ' ').title()}</h4>
                    <p><strong>Requester:</strong> {req['requester']}</p>
                    <p><strong>Item:</strong> {req['item']} | <strong>Quantity:</strong> {req['quantity']}</p>
                    <p><strong>Responses:</strong> {req['responses']} | <strong>Created:</strong> {time_str}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 16px; font-weight: bold; color: {urgency_color[req['urgency']]};">
                        {req['urgency']}
                    </div>
                    <div style="font-size: 14px; color: {status_color[req['status']]};">
                        {req['status']}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(f"💬 Respond", key=f"respond_{req['request_id']}"):
                st.info(f"Response interface for {req['request_id']} would open here")
        
        with col2:
            if st.button(f"👀 View Details", key=f"details_{req['request_id']}"):
                st.info(f"Detailed view for {req['request_id']} would open here")
        
        with col3:
            if req['status'] == 'OPEN':
                if st.button(f"🤝 Join Coordination", key=f"join_{req['request_id']}"):
                    st.success(f"Joined coordination for {req['request_id']}")
    
    # Create new coordination request
    st.markdown("### ➕ Create Coordination Request")
    
    with st.expander("Create New Request"):
        col1, col2 = st.columns(2)
        
        with col1:
            request_type = st.selectbox(
                "Request Type",
                options=['EMERGENCY_SUPPLY', 'TRANSPORT_SHARING', 'JOINT_PROCUREMENT', 'INFORMATION_SHARING'],
                help="Type of coordination needed"
            )
            
            urgency_level = st.selectbox(
                "Urgency Level",
                options=['LOW', 'MEDIUM', 'HIGH'],
                index=1,
                help="Priority level for this request"
            )
        
        with col2:
            target_partners = st.multiselect(
                "Target Partners",
                options=['Red Cross Regional', 'WHO Emergency', 'Health Ministry', 'UNICEF Supply', 'All Partners'],
                default=['All Partners'],
                help="Organizations to notify about this request"
            )
        
        request_description = st.text_area(
            "Request Description",
            placeholder="Describe what coordination is needed, including specific requirements, timelines, and expected outcomes...",
            help="Provide detailed information about the coordination request"
        )
        
        if st.button("📤 Submit Coordination Request", type="primary"):
            if request_description.strip():
                request_id = f"COORD_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                
                st.success(f"""
                ✅ Coordination request submitted successfully!
                
                **Request ID:** {request_id}
                **Type:** {request_type}
                **Urgency:** {urgency_level}
                **Target Partners:** {', '.join(target_partners)}
                
                Partners will be notified and can respond through their coordination centers.
                """)
            else:
                st.error("Please provide a description for the coordination request.")

def generate_mock_regional_data():
    """Generate mock regional data for visualization"""
    
    regions = ['North District', 'South District', 'Central Region', 'East Region', 'West Region']
    
    regional_data = []
    for region in regions:
        risk_level = np.random.choice(['LOW', 'MEDIUM', 'HIGH'], p=[0.4, 0.4, 0.2])
        risk_score = {
            'LOW': np.random.uniform(1, 3),
            'MEDIUM': np.random.uniform(3, 6),
            'HIGH': np.random.uniform(6, 10)
        }[risk_level]
        
        regional_data.append({
            'region': region,
            'risk_level': risk_level,
            'risk_score': risk_score,
            'critical_items': np.random.randint(5, 25),
            'surplus_available': np.random.randint(0, 15),
            'total_facilities': np.random.randint(8, 20)
        })
    
    return pd.DataFrame(regional_data)