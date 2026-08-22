# SmartStock Guardian+ Architecture 🏗️

## System Overview

SmartStock Guardian+ implements a modern, cloud-native architecture designed for scalability, reliability, and security. The system follows a three-tier architecture with clear separation of concerns.

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │   Streamlit     │  │   Components    │  │   Plotly    │ │
│  │   Dashboard     │  │   (Modular)     │  │ Visualizations│ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │   Inventory     │  │   Risk          │  │ Collaboration│ │
│  │   Intelligence  │  │   Assessment    │  │   Engine     │ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                      DATA LAYER                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ │
│  │   Snowflake     │  │   Dynamic       │  │   Secure    │ │
│  │   Tables        │  │   Tables        │  │   Views     │ │
│  └─────────────────┘  └─────────────────┘  └─────────────┘ │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │   Streams &     │  │   Tasks         │                  │
│  │   Change Data   │  │   (Automation)  │                  │
│  └─────────────────┘  └─────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Data Layer (Snowflake)

#### Base Tables
- **`daily_inventory`**: Core inventory transactions and stock levels
- **`transfer_requests`**: Inter-facility transfer coordination
- **`external_risks`**: Risk factors affecting inventory planning
- **`alert_events`**: Audit trail of system alerts and notifications

#### Dynamic Tables (Auto-Refreshing Intelligence)
- **`inventory_health`**: Single source of truth for inventory status
  - Refreshes daily at 6 AM UTC
  - Calculates days of stock remaining
  - Applies risk escalation logic
  - Generates reorder recommendations

- **`overstock_opportunities`**: Identifies surplus inventory for transfers
  - Refreshes daily
  - Calculates excess stock beyond 30-day supply
  - Enables collaborative redistribution

- **`critical_alerts_summary`**: Aggregated alert metrics
  - Refreshes every 4 hours
  - Provides dashboard KPIs
  - Tracks alert trends

#### Streams & Tasks (Real-Time Processing)
- **`inventory_changes_stream`**: Tracks all inventory table changes
- **`transfer_requests_stream`**: Monitors transfer request updates
- **Automated Tasks**:
  - Daily dynamic table refresh
  - Critical alert logging (every 4 hours)
  - Auto-suggest transfers (daily at 8 AM)
  - Cleanup old records (monthly)

#### Secure Views (Zero-Trust Sharing)
- **`shared_inventory_status`**: Status-only view for external partners
- **`transfer_coordination_view`**: Aggregated transfer opportunities
- **`emergency_coordination`**: Emergency response prioritization
- **Row Access Policies**: Location-based data access control
- **Column Masking**: Quantity masking based on user roles

### 2. Business Logic Layer

#### Inventory Intelligence Engine
```python
# Core algorithm for stock status determination
def calculate_stock_status(days_left, lead_time, external_risk):
    if external_risk == 'HIGH' and days_left < (lead_time + 3):
        return 'CRITICAL'
    elif days_left < lead_time:
        return 'CRITICAL'
    elif days_left < (lead_time + 3):
        return 'WARNING'
    else:
        return 'SAFE'
```

#### Risk Assessment Engine
- **Vulnerability Scoring**: Multi-factor risk assessment
- **External Risk Integration**: Weather, supply chain, demand factors
- **Scenario Simulation**: Monte Carlo-based what-if analysis
- **Predictive Modeling**: Time series forecasting for demand

#### Collaboration Engine
- **Smart Transfer Matching**: Algorithm matches surplus with shortages
- **Privacy-Preserving Sharing**: Differential privacy techniques
- **Trust-Based Access Control**: Dynamic permission management
- **Coordination Workflow**: Multi-party approval processes

### 3. Presentation Layer

#### Streamlit Dashboard Architecture
```
app.py (Main Controller)
├── components/
│   ├── heatmap.py      # Interactive inventory visualization
│   ├── alerts.py       # Real-time alert management
│   ├── reorder.py      # Intelligent procurement planning
│   ├── transfers.py    # Collaborative redistribution
│   ├── risks.py        # Risk assessment and mitigation
│   ├── simulator.py    # Scenario planning and what-if analysis
│   └── sharing.py      # Zero-trust collaboration hub
```

#### Component Design Patterns
- **Modular Architecture**: Each component is self-contained
- **State Management**: Streamlit session state for user interactions
- **Caching Strategy**: `@st.cache_data` for performance optimization
- **Responsive Design**: Mobile-friendly layouts and visualizations

## Data Flow Architecture

### 1. Ingestion Flow
```
External Systems → daily_inventory → inventory_changes_stream → Dynamic Tables
```

### 2. Processing Flow
```
Raw Data → Business Logic → Aggregated Metrics → Dashboard Components
```

### 3. Collaboration Flow
```
Internal Data → Secure Views → Partner APIs → External Dashboards
```

## Security Architecture

### Zero-Trust Principles
1. **Never Trust, Always Verify**: Every data access is authenticated and authorized
2. **Least Privilege Access**: Users get minimum required permissions
3. **Assume Breach**: System designed to limit damage from compromised accounts

### Data Protection Layers
```
┌─────────────────────────────────────────┐
│           Application Security           │
│  • Authentication & Authorization       │
│  • Input Validation & Sanitization     │
│  • Session Management                   │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│            Network Security             │
│  • TLS/SSL Encryption                  │
│  • VPN Access Controls                 │
│  • Firewall Rules                      │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│             Data Security               │
│  • Row-Level Security                  │
│  • Column Masking                      │
│  • Encryption at Rest                  │
│  • Audit Logging                       │
└─────────────────────────────────────────┘
```

### Privacy-Preserving Techniques
- **Data Minimization**: Only necessary data is shared
- **Aggregation**: Raw quantities replaced with status indicators
- **Anonymization**: Location and organization identifiers masked
- **Differential Privacy**: Statistical noise added to prevent re-identification

## Scalability Design

### Horizontal Scaling
- **Snowflake Auto-Scaling**: Warehouse scales based on query load
- **Streamlit Multi-Instance**: Load balancer distributes user sessions
- **Component Isolation**: Independent scaling of dashboard components

### Performance Optimization
- **Query Optimization**: Efficient SQL patterns and indexing
- **Caching Strategy**: Multi-level caching (Snowflake, Streamlit, Browser)
- **Lazy Loading**: Components load data only when needed
- **Batch Processing**: Bulk operations for data updates

### Resource Management
```python
# Snowflake resource optimization
WAREHOUSE_SIZE = 'SMALL'  # Auto-scales up during peak usage
QUERY_TIMEOUT = 300       # 5-minute timeout for long queries
RESULT_CACHE = True       # Enable result caching
```

## Integration Architecture

### External System Interfaces
- **ERP Systems**: Inventory data ingestion via APIs
- **Supply Chain**: Vendor and procurement system integration
- **Emergency Systems**: Alert forwarding to emergency response
- **Partner Organizations**: Secure data sharing APIs

### API Design
```python
# RESTful API endpoints for external integration
/api/v1/inventory/status     # GET inventory status
/api/v1/alerts/critical      # GET critical alerts
/api/v1/transfers/requests   # POST transfer requests
/api/v1/coordination/join    # POST coordination participation
```

## Monitoring & Observability

### System Metrics
- **Performance**: Query execution times, dashboard load times
- **Usage**: User sessions, component interactions, data exports
- **Health**: System uptime, error rates, alert response times
- **Business**: Inventory turns, stockout prevention, cost savings

### Alerting Strategy
```
Critical Alerts (Immediate Response)
├── System Down
├── Data Pipeline Failure
└── Security Breach

Warning Alerts (4-Hour Response)
├── Performance Degradation
├── High Error Rates
└── Capacity Thresholds

Info Alerts (Daily Review)
├── Usage Statistics
├── Performance Trends
└── Maintenance Reminders
```

## Disaster Recovery

### Backup Strategy
- **Snowflake Time Travel**: 90-day data recovery capability
- **Configuration Backup**: Infrastructure as Code (IaC)
- **Application Backup**: Git-based version control
- **Documentation Backup**: Multiple repository mirrors

### Recovery Procedures
1. **RTO (Recovery Time Objective)**: 4 hours for full system restoration
2. **RPO (Recovery Point Objective)**: 1 hour maximum data loss
3. **Failover Process**: Automated switching to backup systems
4. **Testing Schedule**: Monthly disaster recovery drills

## Future Architecture Considerations

### Planned Enhancements
- **Machine Learning Pipeline**: Predictive analytics for demand forecasting
- **Real-Time Streaming**: Apache Kafka for real-time data ingestion
- **Mobile Applications**: Native iOS/Android apps for field workers
- **Blockchain Integration**: Supply chain transparency and traceability

### Technology Evolution
- **Serverless Computing**: AWS Lambda for event-driven processing
- **Container Orchestration**: Kubernetes for microservices deployment
- **Edge Computing**: Local processing for remote locations
- **AI/ML Platform**: Integrated machine learning model deployment

---

This architecture provides a solid foundation for humanitarian inventory management while maintaining flexibility for future enhancements and scaling requirements.