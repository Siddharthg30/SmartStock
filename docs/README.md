# SmartStock Guardian+ 🏥

**AI-Powered Inventory Intelligence for Humanitarian Organizations**

SmartStock Guardian+ is a production-ready, collaborative inventory intelligence platform designed specifically for NGOs, hospitals, and public distribution systems. Built on Snowflake and Streamlit, it provides real-time inventory monitoring, predictive analytics, and zero-trust data sharing capabilities.

## 🌟 Key Features

### 📊 Real-Time Inventory Intelligence
- **Dynamic Tables**: Auto-refreshing inventory health metrics
- **Smart Alerts**: Critical and warning notifications with urgency scoring
- **Predictive Analytics**: Days of stock remaining with lead time analysis
- **Risk Assessment**: External risk factor integration and escalation

### 🤝 Collaborative Platform
- **Transfer Management**: Inter-facility inventory redistribution
- **Smart Suggestions**: AI-powered transfer recommendations
- **Zero-Trust Sharing**: Privacy-preserving data collaboration
- **Coordination Hub**: Real-time partner communication

### 🎯 Advanced Analytics
- **Scenario Simulator**: What-if analysis for emergency planning
- **Reorder Optimization**: Intelligent quantity calculations with safety buffers
- **Vulnerability Assessment**: Risk-adjusted inventory planning
- **Performance Dashboards**: Interactive visualizations and heatmaps

## 🚀 Quick Start

### Prerequisites
- Snowflake account with COMPUTE_WH warehouse
- Python 3.8+ with pip
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd smartstock-guardian-plus
   ```

2. **Install Python dependencies**
   ```bash
   pip install streamlit pandas plotly numpy snowflake-connector-python
   ```

3. **Set up Snowflake database**
   ```sql
   -- Run SQL files in order:
   -- 1. sql/01_tables.sql
   -- 2. sql/02_dynamic_tables.sql  
   -- 3. sql/03_streams_tasks.sql
   -- 4. sql/04_secure_views.sql
   ```

4. **Configure Snowflake connection**
   Create `.streamlit/secrets.toml`:
   ```toml
   [snowflake]
   account = "your-account"
   user = "your-username"
   password = "your-password"
   database = "your-database"
   schema = "PUBLIC"
   warehouse = "COMPUTE_WH"
   ```

5. **Launch the application**
   ```bash
   streamlit run streamlit/app.py
   ```

## 📁 Project Structure

```
smartstock-guardian-plus/
├── sql/                          # Snowflake SQL scripts
│   ├── 01_tables.sql            # Base tables and sample data
│   ├── 02_dynamic_tables.sql    # Auto-refreshing intelligence
│   ├── 03_streams_tasks.sql     # Real-time processing
│   └── 04_secure_views.sql      # Privacy-preserving views
├── streamlit/                   # Streamlit application
│   ├── app.py                   # Main dashboard
│   └── components/              # Modular components
│       ├── heatmap.py          # Inventory visualization
│       ├── alerts.py           # Critical alerts dashboard
│       ├── reorder.py          # Reorder recommendations
│       ├── transfers.py        # Transfer management
│       ├── risks.py            # Risk assessment
│       ├── simulator.py        # Scenario simulation
│       └── sharing.py          # Collaboration hub
└── docs/                       # Documentation
    ├── README.md               # This file
    ├── architecture.md         # System architecture
    └── impact.md              # AI-for-Good impact
```

## 🎮 Demo Walkthrough

### 1. Overview Dashboard
- Launch the app and explore the main dashboard
- Review key metrics: critical items, risk scores, facility status
- Examine the status distribution charts and recent activity

### 2. Inventory Heatmap
- Navigate to "🔥 Inventory Heatmap"
- Filter by locations and items
- Switch between stock status, days remaining, and risk level views
- Export data for external analysis

### 3. Critical Alerts
- Visit "⚠️ Critical Alerts" 
- Review priority action items sorted by urgency
- Use action buttons to create reorders and transfers
- Configure alert thresholds

### 4. Reorder Recommendations
- Go to "📦 Reorder Recommendations"
- Adjust safety buffers and batch parameters
- Review AI-generated purchase orders
- Export reorder reports

### 5. Transfer Management
- Access "🔄 Transfer Management"
- Review smart transfer suggestions
- Create and approve transfer requests
- Monitor transfer network analytics

### 6. Risk Assessment
- Navigate to "⚡ Risk Assessment"
- Explore risk distribution maps
- Run vulnerability assessments
- Simulate risk scenarios

### 7. Scenario Simulator
- Visit "🎯 Scenario Simulator"
- Adjust demand multipliers and lead times
- Run what-if simulations
- Analyze projected outcomes

### 8. Collaboration Hub
- Access "🤝 Collaboration Hub"
- Review partner network status
- Configure privacy controls
- Coordinate with other organizations

## 🔧 Configuration

### Snowflake Setup
1. Create a dedicated database and schema
2. Ensure COMPUTE_WH warehouse is available
3. Grant appropriate permissions to your user
4. Run SQL scripts in the specified order

### Streamlit Configuration
- Customize the app theme in `.streamlit/config.toml`
- Adjust page layout and sidebar settings
- Configure caching for better performance

### Data Sources
- The demo includes sample data for 3 locations and 9 items
- Replace with your actual inventory data
- Maintain the same table structure for compatibility

## 🛡️ Security & Privacy

### Zero-Trust Architecture
- Row-level security policies
- Column masking for sensitive data
- Secure views for external sharing
- Granular access controls

### Data Privacy
- No raw quantities shared externally
- Aggregated metrics only
- Partner-specific access levels
- Comprehensive audit logging

## 📈 Performance Optimization

### Snowflake Optimization
- Dynamic tables for auto-refresh
- Streams for change tracking
- Tasks for automated processing
- Efficient query patterns

### Streamlit Optimization
- Component-based architecture
- Efficient data loading
- Caching strategies
- Responsive design

## 🤝 Contributing

We welcome contributions from the humanitarian technology community:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests and documentation
5. Submit a pull request

## 📞 Support

For technical support or questions:
- Create an issue in the repository
- Contact the development team
- Join our community discussions

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built for humanitarian organizations worldwide
- Powered by Snowflake's data platform
- Visualized with Streamlit and Plotly
- Inspired by real-world inventory challenges

---

**SmartStock Guardian+** - Empowering humanitarian organizations with intelligent inventory management for better service delivery and impact. 🌍