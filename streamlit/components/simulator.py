"""
Scenario Simulator Component
What-if analysis for inventory planning and decision making
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

def render_scenario_simulator(inventory_df):
    """Render scenario simulation dashboard"""
    
    st.header("🎯 Scenario Simulator")
    st.markdown("What-if analysis for inventory planning and emergency preparedness")
    
    # Simulation controls
    st.subheader("⚙️ Simulation Parameters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        demand_multiplier = st.slider(
            "Demand Multiplier",
            min_value=0.1,
            max_value=5.0,
            value=1.0,
            step=0.1,
            help="Multiply current demand by this factor (1.0 = normal demand)"
        )
    
    with col2:
        lead_time_delay = st.slider(
            "Lead Time Delay (days)",
            min_value=0,
            max_value=30,
            value=0,
            help="Additional days added to normal lead times"
        )
    
    with col3:
        emergency_supply = st.number_input(
            "Emergency Supply Injection",
            min_value=0,
            max_value=10000,
            value=0,
            step=100,
            help="Additional units to inject into system"
        )
    
    # Advanced parameters
    with st.expander("🔧 Advanced Parameters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            supply_disruption = st.slider(
                "Supply Disruption (%)",
                min_value=0,
                max_value=100,
                value=0,
                help="Percentage of expected deliveries that will be delayed/cancelled"
            )
        
        with col2:
            seasonal_factor = st.slider(
                "Seasonal Demand Factor",
                min_value=0.5,
                max_value=2.0,
                value=1.0,
                step=0.1,
                help="Seasonal adjustment to demand patterns"
            )
        
        with col3:
            simulation_days = st.slider(
                "Simulation Period (days)",
                min_value=7,
                max_value=90,
                value=30,
                help="Number of days to simulate forward"
            )
    
    # Item selection for detailed simulation
    st.subheader("🎯 Focus Items")
    
    selected_items = st.multiselect(
        "Select items for detailed simulation",
        options=inventory_df['item'].unique(),
        default=inventory_df['item'].unique()[:5],
        help="Choose specific items to analyze in detail"
    )
    
    selected_locations = st.multiselect(
        "Select locations",
        options=inventory_df['location'].unique(),
        default=inventory_df['location'].unique(),
        help="Choose locations to include in simulation"
    )
    
    # Run simulation button
    if st.button("🚀 Run Simulation", type="primary"):
        run_inventory_simulation(
            inventory_df, 
            selected_items, 
            selected_locations,
            demand_multiplier,
            lead_time_delay,
            emergency_supply,
            supply_disruption,
            seasonal_factor,
            simulation_days
        )

def run_inventory_simulation(inventory_df, selected_items, selected_locations, 
                           demand_multiplier, lead_time_delay, emergency_supply,
                           supply_disruption, seasonal_factor, simulation_days):
    """Run the inventory simulation with given parameters"""
    
    # Filter data
    sim_data = inventory_df[
        (inventory_df['item'].isin(selected_items)) &
        (inventory_df['location'].isin(selected_locations))
    ].copy()
    
    if len(sim_data) == 0:
        st.error("No data matches the selected filters.")
        return
    
    # Initialize simulation results
    simulation_results = []
    daily_projections = []
    
    # Run simulation for each item-location combination
    for _, item in sim_data.iterrows():
        # Calculate simulation parameters
        base_daily_usage = item['avg_daily_usage']
        adjusted_daily_usage = base_daily_usage * demand_multiplier * seasonal_factor
        adjusted_lead_time = item['lead_time_days'] + lead_time_delay
        
        # Distribute emergency supply proportionally
        item_emergency_supply = emergency_supply * (base_daily_usage / sim_data['avg_daily_usage'].sum()) if emergency_supply > 0 else 0
        
        # Simulate day by day
        current_stock = item['current_stock'] + item_emergency_supply
        days_data = []
        stockout_day = None
        reorder_triggered = False
        
        for day in range(simulation_days):
            # Daily consumption
            daily_consumption = np.random.poisson(adjusted_daily_usage)  # Add randomness
            current_stock = max(0, current_stock - daily_consumption)
            
            # Check for stockout
            if current_stock == 0 and stockout_day is None:
                stockout_day = day + 1
            
            # Reorder logic (simplified)
            if current_stock <= (adjusted_daily_usage * adjusted_lead_time) and not reorder_triggered:
                reorder_triggered = True
                # Simulate reorder arrival (accounting for supply disruption)
                if np.random.random() > (supply_disruption / 100):
                    reorder_arrival_day = day + adjusted_lead_time
                    if reorder_arrival_day < simulation_days:
                        # Add reorder quantity on arrival day
                        reorder_qty = adjusted_daily_usage * (adjusted_lead_time + 3)  # Safety buffer
                        days_data.append({
                            'day': reorder_arrival_day,
                            'reorder_arrival': reorder_qty
                        })
            
            days_data.append({
                'day': day + 1,
                'stock_level': current_stock,
                'daily_usage': daily_consumption,
                'cumulative_usage': sum([d.get('daily_usage', 0) for d in days_data]),
                'reorder_arrival': 0
            })
        
        # Calculate final metrics
        final_stock = current_stock
        total_consumption = sum([d['daily_usage'] for d in days_data])
        avg_daily_consumption = total_consumption / simulation_days
        
        # Determine final status
        if stockout_day:
            final_status = 'STOCKOUT'
        elif final_stock < (avg_daily_consumption * adjusted_lead_time):
            final_status = 'CRITICAL'
        elif final_stock < (avg_daily_consumption * (adjusted_lead_time + 3)):
            final_status = 'WARNING'
        else:
            final_status = 'SAFE'
        
        simulation_results.append({
            'location': item['location'],
            'item': item['item'],
            'initial_stock': item['current_stock'],
            'emergency_injection': item_emergency_supply,
            'final_stock': final_stock,
            'total_consumption': total_consumption,
            'avg_daily_consumption': avg_daily_consumption,
            'stockout_day': stockout_day,
            'final_status': final_status,
            'reorder_triggered': reorder_triggered,
            'original_status': item['stock_status']
        })
        
        # Store daily projections for visualization
        for day_data in days_data:
            daily_projections.append({
                'location': item['location'],
                'item': item['item'],
                'day': day_data['day'],
                'stock_level': day_data['stock_level'],
                'daily_usage': day_data['daily_usage']
            })
    
    # Display simulation results
    display_simulation_results(simulation_results, daily_projections, simulation_days)

def display_simulation_results(simulation_results, daily_projections, simulation_days):
    """Display the simulation results"""
    
    results_df = pd.DataFrame(simulation_results)
    projections_df = pd.DataFrame(daily_projections)
    
    st.subheader("📊 Simulation Results")
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        stockouts = len(results_df[results_df['stockout_day'].notna()])
        st.metric(
            "Stockouts",
            stockouts,
            delta=stockouts - len(results_df[results_df['original_status'] == 'CRITICAL']),
            help="Items that will run out of stock"
        )
    
    with col2:
        critical_items = len(results_df[results_df['final_status'] == 'CRITICAL'])
        st.metric(
            "Critical Items",
            critical_items,
            help="Items in critical status at end of simulation"
        )
    
    with col3:
        avg_consumption_change = (results_df['avg_daily_consumption'].mean() / 
                                results_df['total_consumption'].mean() * simulation_days - 1) * 100
        st.metric(
            "Consumption Change",
            f"{avg_consumption_change:.1f}%",
            help="Change in average daily consumption"
        )
    
    with col4:
        reorders_triggered = len(results_df[results_df['reorder_triggered'] == True])
        st.metric(
            "Reorders Triggered",
            reorders_triggered,
            help="Number of automatic reorders triggered"
        )
    
    # Status comparison
    st.subheader("📈 Status Comparison: Before vs After")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Original status distribution
        original_status = results_df['original_status'].value_counts()
        fig_original = px.pie(
            values=original_status.values,
            names=original_status.index,
            title="Original Status Distribution",
            color=original_status.index,
            color_discrete_map={
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800',
                'SAFE': '#4caf50'
            }
        )
        st.plotly_chart(fig_original, use_container_width=True)
    
    with col2:
        # Simulated status distribution
        final_status = results_df['final_status'].value_counts()
        fig_final = px.pie(
            values=final_status.values,
            names=final_status.index,
            title="Simulated Status Distribution",
            color=final_status.index,
            color_discrete_map={
                'STOCKOUT': '#8b0000',
                'CRITICAL': '#f44336',
                'WARNING': '#ff9800',
                'SAFE': '#4caf50'
            }
        )
        st.plotly_chart(fig_final, use_container_width=True)
    
    # Stock level projections
    st.subheader("📉 Stock Level Projections")
    
    # Select item for detailed view
    selected_item_detail = st.selectbox(
        "Select item for detailed projection",
        options=results_df['item'].unique(),
        help="View day-by-day stock levels for selected item"
    )
    
    if selected_item_detail:
        item_projections = projections_df[projections_df['item'] == selected_item_detail]
        
        fig_projection = px.line(
            item_projections,
            x='day',
            y='stock_level',
            color='location',
            title=f"Stock Level Projection: {selected_item_detail}",
            markers=True
        )
        
        # Add stockout threshold line
        avg_usage = item_projections.groupby('location')['daily_usage'].mean()
        for location in item_projections['location'].unique():
            location_usage = avg_usage.get(location, 0)
            fig_projection.add_hline(
                y=location_usage * 7,  # 7-day threshold
                line_dash="dash",
                line_color="red",
                annotation_text=f"7-day threshold ({location})"
            )
        
        fig_projection.update_layout(
            xaxis_title="Day",
            yaxis_title="Stock Level",
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_projection, use_container_width=True)
    
    # Detailed results table
    st.subheader("📋 Detailed Results")
    
    # Format results for display
    display_results = results_df.copy()
    display_results['stockout_day'] = display_results['stockout_day'].fillna('No stockout')
    display_results['emergency_injection'] = display_results['emergency_injection'].round(0)
    display_results['final_stock'] = display_results['final_stock'].round(0)
    display_results['avg_daily_consumption'] = display_results['avg_daily_consumption'].round(1)
    
    # Color code by status
    def highlight_status(row):
        if row['final_status'] == 'STOCKOUT':
            return ['background-color: #ffebee'] * len(row)
        elif row['final_status'] == 'CRITICAL':
            return ['background-color: #fff3e0'] * len(row)
        elif row['final_status'] == 'WARNING':
            return ['background-color: #f3e5f5'] * len(row)
        else:
            return ['background-color: #e8f5e8'] * len(row)
    
    styled_results = display_results.style.apply(highlight_status, axis=1)
    st.dataframe(styled_results, use_container_width=True, hide_index=True)
    
    # Scenario insights
    st.subheader("💡 Scenario Insights")
    
    insights = generate_scenario_insights(results_df)
    
    for insight in insights:
        if insight['type'] == 'warning':
            st.warning(f"⚠️ {insight['message']}")
        elif insight['type'] == 'error':
            st.error(f"🚨 {insight['message']}")
        elif insight['type'] == 'success':
            st.success(f"✅ {insight['message']}")
        else:
            st.info(f"ℹ️ {insight['message']}")
    
    # Export simulation results
    with st.expander("📥 Export Simulation Data"):
        csv_results = results_df.to_csv(index=False)
        csv_projections = projections_df.to_csv(index=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📊 Download Results Summary",
                data=csv_results,
                file_name=f"simulation_results_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )
        
        with col2:
            st.download_button(
                label="📈 Download Daily Projections",
                data=csv_projections,
                file_name=f"simulation_projections_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )

def generate_scenario_insights(results_df):
    """Generate insights from simulation results"""
    
    insights = []
    
    # Stockout analysis
    stockouts = results_df[results_df['stockout_day'].notna()]
    if len(stockouts) > 0:
        avg_stockout_day = stockouts['stockout_day'].mean()
        insights.append({
            'type': 'error',
            'message': f"{len(stockouts)} items will experience stockouts, averaging {avg_stockout_day:.1f} days into the simulation."
        })
        
        # Earliest stockout
        earliest_stockout = stockouts.loc[stockouts['stockout_day'].idxmin()]
        insights.append({
            'type': 'warning',
            'message': f"First stockout: {earliest_stockout['item']} at {earliest_stockout['location']} on day {earliest_stockout['stockout_day']:.0f}."
        })
    else:
        insights.append({
            'type': 'success',
            'message': "No stockouts predicted during the simulation period."
        })
    
    # Status changes
    status_changes = results_df[results_df['original_status'] != results_df['final_status']]
    if len(status_changes) > 0:
        deteriorated = status_changes[
            (status_changes['original_status'] == 'SAFE') & 
            (status_changes['final_status'].isin(['CRITICAL', 'WARNING', 'STOCKOUT']))
        ]
        
        if len(deteriorated) > 0:
            insights.append({
                'type': 'warning',
                'message': f"{len(deteriorated)} items deteriorated from SAFE to critical status."
            })
    
    # Reorder effectiveness
    reorders = results_df[results_df['reorder_triggered'] == True]
    if len(reorders) > 0:
        successful_reorders = reorders[reorders['final_status'] != 'STOCKOUT']
        success_rate = len(successful_reorders) / len(reorders) * 100
        
        insights.append({
            'type': 'info',
            'message': f"{len(reorders)} reorders triggered with {success_rate:.1f}% success rate in preventing stockouts."
        })
    
    # Emergency supply impact
    emergency_items = results_df[results_df['emergency_injection'] > 0]
    if len(emergency_items) > 0:
        prevented_stockouts = emergency_items[emergency_items['stockout_day'].isna()]
        insights.append({
            'type': 'success',
            'message': f"Emergency supply injection potentially prevented {len(prevented_stockouts)} stockouts."
        })
    
    # High consumption items
    high_consumption = results_df[results_df['avg_daily_consumption'] > results_df['avg_daily_consumption'].quantile(0.8)]
    if len(high_consumption) > 0:
        insights.append({
            'type': 'info',
            'message': f"{len(high_consumption)} items showed high consumption patterns - consider increasing safety stock."
        })
    
    return insights