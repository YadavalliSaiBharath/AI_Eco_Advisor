#!/usr/bin/env python3
"""
AI Eco-Advisor Web Dashboard
Beautiful web interface with interactive charts and visualizations
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sqlite3
import json
from collections import defaultdict
import math

# Import our EcoAdvisor class
from eco_advisor import EcoAdvisor

# Set page configuration
st.set_page_config(
    page_title="🌱 AI Eco-Advisor",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .achievement-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .insights-container {
        display: flex;
        gap: 16px;
        align-items: stretch;
        margin-bottom: 2rem;
    }
    .insight-card {
        background: #f0f8ff;
        border-left: 4px solid #2E8B57;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
        color: #333 !important;
        min-height: 180px;
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        transition: border-color 0.3s;
    }
</style>
""", unsafe_allow_html=True)

class EcoDashboard:
    def __init__(self):
        self.advisor = EcoAdvisor()
        self.load_data()

    def load_data(self):
        """Load data from the database"""
        conn = sqlite3.connect(self.advisor.db_path)
        query = """
        SELECT id, habit_type, amount, carbon_impact, timestamp, notes
        FROM habits
        ORDER BY timestamp DESC
        """
        self.df = pd.read_sql_query(query, conn)
        conn.close()

        # Convert timestamp to datetime
        if not self.df.empty:
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            self.df['date'] = self.df['timestamp'].dt.date
            self.df['hour'] = self.df['timestamp'].dt.hour

    def get_summary_stats(self, days=7):
        """Get summary statistics for the dashboard"""
        if self.df.empty:
            return {
                'total_carbon': 0,
                'total_entries': 0,
                'avg_daily': 0,
                'top_habit': 'None',
                'unique_habits': 0
            }

        cutoff_date = datetime.now().date() - timedelta(days=days)
        recent_df = self.df[self.df['date'] >= cutoff_date]

        if recent_df.empty:
            return self.get_summary_stats(30)  # Try with month if week is empty

        total_carbon = recent_df['carbon_impact'].sum()
        total_entries = len(recent_df)
        avg_daily = total_carbon / days

        top_habit = recent_df.groupby('habit_type')['carbon_impact'].sum().idxmax()
        unique_habits = recent_df['habit_type'].nunique()

        return {
            'total_carbon': total_carbon,
            'total_entries': total_entries,
            'avg_daily': avg_daily,
            'top_habit': top_habit,
            'unique_habits': unique_habits
        }

    def create_carbon_timeline(self):
        """Create carbon footprint timeline chart"""
        if self.df.empty:
            return None

        daily_carbon = self.df.groupby('date')['carbon_impact'].sum().reset_index()

        fig = px.line(
            daily_carbon,
            x='date',
            y='carbon_impact',
            title='📈 Daily Carbon Footprint',
            labels={'carbon_impact': 'CO2 (kg)', 'date': 'Date'},
            line_shape='spline'
        )
        fig.update_traces(mode='lines+markers', line_color='#2E8B57')
        fig.update_layout(height=400)
        return fig

    def create_habit_breakdown(self, days=7):
        """Create habit breakdown pie chart"""
        if self.df.empty:
            return None

        cutoff_date = datetime.now().date() - timedelta(days=days)
        recent_df = self.df[self.df['date'] >= cutoff_date]

        if recent_df.empty:
            return None

        habit_totals = recent_df.groupby('habit_type')['carbon_impact'].sum().reset_index()
        habit_totals = habit_totals.sort_values('carbon_impact', ascending=False).head(10)

        fig = px.pie(
            habit_totals,
            values='carbon_impact',
            names='habit_type',
            title=f'🥧 Carbon Impact by Habit (Last {days} days)',
            color_discrete_sequence=px.colors.sequential.Viridis
        )
        fig.update_layout(height=400)
        return fig

    def create_hourly_pattern(self):
        """Create hourly activity pattern chart"""
        if self.df.empty:
            return None

        hourly_data = self.df.groupby('hour')['carbon_impact'].sum().reset_index()

        fig = px.bar(
            hourly_data,
            x='hour',
            y='carbon_impact',
            title='🕐 Carbon Impact by Hour of Day',
            labels={'carbon_impact': 'CO2 (kg)', 'hour': 'Hour'},
            color='carbon_impact',
            color_continuous_scale='Reds'
        )
        fig.update_layout(height=400)
        return fig

    def create_trend_analysis(self):
        """Create trend analysis chart"""
        if self.df.empty:
            return None

        # Weekly rolling average
        daily_carbon = self.df.groupby('date')['carbon_impact'].sum().reset_index()
        daily_carbon = daily_carbon.sort_values('date')
        daily_carbon['rolling_avg'] = daily_carbon['carbon_impact'].rolling(window=7).mean()

        fig = go.Figure()

        # Daily carbon
        fig.add_trace(go.Scatter(
            x=daily_carbon['date'],
            y=daily_carbon['carbon_impact'],
            mode='lines',
            name='Daily CO2',
            line=dict(color='#FF6B6B', width=2)
        ))

        # Rolling average
        fig.add_trace(go.Scatter(
            x=daily_carbon['date'],
            y=daily_carbon['rolling_avg'],
            mode='lines',
            name='7-Day Average',
            line=dict(color='#2E8B57', width=3)
        ))

        fig.update_layout(
            title='📊 Carbon Footprint Trend Analysis',
            xaxis_title='Date',
            yaxis_title='CO2 (kg)',
            height=400
        )

        return fig

    def get_ai_insights(self):
        """Generate AI-powered insights for the dashboard"""
        stats = self.get_summary_stats()

        insights = []

        # Carbon level assessment
        daily_avg = stats['avg_daily']
        if daily_avg < 5:
            insights.append({
                'type': 'success',
                'icon': '🌟',
                'title': 'Excellent Progress!',
                'message': f'Your daily footprint of {daily_avg:.1f}kg CO2 is below the global average of ~16kg.'
            })
        elif daily_avg < 10:
            insights.append({
                'type': 'info',
                'icon': '👍',
                'title': 'Good Job!',
                'message': f"You're below average at {daily_avg:.1f}kg CO2 daily, but there's room for improvement."
            })
        else:
            insights.append({
                'type': 'warning',
                'icon': '⚠️',
                'title': 'Room for Improvement',
                'message': f'Your {daily_avg:.1f}kg CO2 daily is above average. Focus on high-impact areas!'
            })

        # Top habit insight
        if stats['top_habit'] != 'None':
            habit_name = stats['top_habit'].replace('_', ' ')
            insights.append({
                'type': 'info',
                'icon': '🎯',
                'title': 'Focus Area Identified',
                'message': f'{habit_name.title()} is your biggest impact source. Small reductions here make a big difference!'
            })

        # Tracking consistency
        if stats['total_entries'] > 0:
            tracking_days = len(self.df['date'].unique())
            avg_entries = stats['total_entries'] / max(tracking_days, 1)
            if avg_entries >= 3:
                insights.append({
                    'type': 'success',
                    'icon': '🔥',
                    'title': 'Consistent Tracker!',
                    'message': f"You're averaging {avg_entries:.1f} entries per day. Keep up the great habit!"
                })
            elif avg_entries >= 1:
                insights.append({
                    'type': 'info',
                    'icon': '📈',
                    'title': 'Building Momentum',
                    'message': f"Track a bit more consistently to unlock better insights and achievements."
                })

        # Achievement progress
        unlocked_count = len([ach for ach in self.advisor.achievements.keys()
                            if self.advisor.achievements[ach]['condition'](self.advisor.user_stats)])
        total_achievements = len(self.advisor.achievements)
        if unlocked_count < total_achievements:
            insights.append({
                'type': 'achievement',
                'icon': '🏆',
                'title': 'Achievement Progress',
                'message': f"{unlocked_count}/{total_achievements} achievements unlocked. Keep going!"
            })

        return insights[:4]  # Limit to 4 insights

def main():
    dashboard = EcoDashboard()

    # Header
    st.markdown('<h1 class="main-header">🌱 AI Eco-Advisor Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("*Your intelligent companion for sustainable living*")

    # Sidebar
    st.sidebar.title("🎛️ Controls")
    st.sidebar.markdown("---")

    # Quick track section
    st.sidebar.subheader("📝 Quick Track")

    # Define habit categories and units for better UX
    habit_info = {
        # Transportation
        'driving_gas': {'unit': 'km', 'desc': 'Distance driven (gas car)', 'step': 1.0, 'min': 0.1},
        'driving_electric': {'unit': 'km', 'desc': 'Distance driven (electric car)', 'step': 1.0, 'min': 0.1},
        'driving_hybrid': {'unit': 'km', 'desc': 'Distance driven (hybrid car)', 'step': 1.0, 'min': 0.1},
        'bus_km': {'unit': 'km', 'desc': 'Distance traveled by bus', 'step': 1.0, 'min': 0.1},
        'train_km': {'unit': 'km', 'desc': 'Distance traveled by train', 'step': 1.0, 'min': 0.1},
        'flight_short': {'unit': 'km', 'desc': 'Flight distance (<1500km)', 'step': 10.0, 'min': 1.0},
        'flight_long': {'unit': 'km', 'desc': 'Flight distance (>1500km)', 'step': 100.0, 'min': 10.0},

        # Food
        'beef_meal': {'unit': 'kg', 'desc': 'Weight of beef consumed', 'step': 0.1, 'min': 0.01},
        'chicken_meal': {'unit': 'kg', 'desc': 'Weight of chicken consumed', 'step': 0.1, 'min': 0.01},
        'lamb_meal': {'unit': 'kg', 'desc': 'Weight of lamb consumed', 'step': 0.1, 'min': 0.01},
        'pork_meal': {'unit': 'kg', 'desc': 'Weight of pork consumed', 'step': 0.1, 'min': 0.01},
        'fish_meal': {'unit': 'kg', 'desc': 'Weight of fish consumed', 'step': 0.1, 'min': 0.01},
        'eggs_meal': {'unit': 'dozen', 'desc': 'Number of eggs (as dozen)', 'step': 0.1, 'min': 0.01},
        'dairy_meal': {'unit': 'liters', 'desc': 'Volume of dairy milk', 'step': 0.1, 'min': 0.01},
        'plant_meal': {'unit': 'kg', 'desc': 'Weight of plant-based food', 'step': 0.1, 'min': 0.01},
        'vegetarian_meal': {'unit': 'kg', 'desc': 'Weight of vegetarian food', 'step': 0.1, 'min': 0.01},

        # Energy & Home
        'electricity_kwh': {'unit': 'kWh', 'desc': 'Electricity consumed', 'step': 1.0, 'min': 0.1},
        'natural_gas_therm': {'unit': 'therms', 'desc': 'Natural gas consumed', 'step': 0.1, 'min': 0.01},
        'heating_oil_gallon': {'unit': 'gallons', 'desc': 'Heating oil consumed', 'step': 1.0, 'min': 0.1},
        'water_liter': {'unit': 'liters', 'desc': 'Water consumed', 'step': 10.0, 'min': 1.0},

        # Consumption
        'plastic_bottle': {'unit': 'bottles', 'desc': 'Number of plastic bottles', 'step': 1.0, 'min': 1.0},
        'cotton_tshirt': {'unit': 'shirts', 'desc': 'Number of cotton t-shirts', 'step': 1.0, 'min': 1.0},
        'jeans': {'unit': 'pairs', 'desc': 'Number of jeans', 'step': 1.0, 'min': 1.0},
        'smartphone': {'unit': 'devices', 'desc': 'Number of smartphones', 'step': 1.0, 'min': 1.0},
        'laptop': {'unit': 'devices', 'desc': 'Number of laptops', 'step': 1.0, 'min': 1.0},

        # Digital
        'streaming_hour': {'unit': 'hours', 'desc': 'Hours of video streaming', 'step': 0.5, 'min': 0.1},
        'email_sent': {'unit': 'emails', 'desc': 'Number of emails sent', 'step': 1.0, 'min': 1.0},
        'google_search': {'unit': 'searches', 'desc': 'Number of Google searches', 'step': 1.0, 'min': 1.0},
        'video_call_hour': {'unit': 'hours', 'desc': 'Hours of video calls', 'step': 0.5, 'min': 0.1},

        # Waste
        'waste_kg': {'unit': 'kg', 'desc': 'Weight of waste generated', 'step': 0.1, 'min': 0.01},
        'recycling_saved': {'unit': 'kg', 'desc': 'Weight of materials recycled', 'step': 0.1, 'min': 0.01},
    }

    habit_options = sorted(dashboard.advisor.carbon_factors.keys())
    selected_habit = st.sidebar.selectbox("Select habit:", habit_options)

    # Show description and unit for selected habit
    if selected_habit in habit_info:
        info = habit_info[selected_habit]
        st.sidebar.caption(f"📏 Unit: {info['desc']}")
        amount = st.sidebar.number_input(
            f"Enter amount ({info['unit']}):",
            min_value=info['min'],
            step=info['step'],
            value=info['step'],
            format="%.2f"
        )
    else:
        st.sidebar.caption("📏 Unit: Amount to track")
        amount = st.sidebar.number_input("Amount:", min_value=0.01, step=0.1)

    notes = st.sidebar.text_input("Notes (optional):", placeholder="Add any additional details...")

    if st.sidebar.button("🚀 Track Habit", type="primary"):
        if amount > 0:
            result = dashboard.advisor.track_habit(selected_habit, amount, notes)
            st.sidebar.success("✅ Habit tracked!")
            st.sidebar.info(result)
            # Refresh data
            dashboard.load_data()
            st.rerun()
        else:
            st.sidebar.error("Please enter a valid amount")

    st.sidebar.markdown("---")

    # Time period selector
    time_periods = {"Week": 7, "Month": 30, "3 Months": 90, "All Time": 3650}
    selected_period = st.sidebar.selectbox("Analysis Period:", list(time_periods.keys()))
    days = time_periods[selected_period]

    st.sidebar.markdown("---")

    # Export section
    st.sidebar.subheader("💾 Export Data")
    if st.sidebar.button("📤 Export to JSON"):
        filename = dashboard.advisor.export_data()
        st.sidebar.success(f"✅ Exported to {filename}")

    # Main content
    if dashboard.df.empty:
        st.info("👋 Welcome! Start by tracking some habits to see your dashboard come to life.")
        st.markdown("""
        ### 🚀 Getting Started
        1. Use the sidebar to track your first habit
        2. View your carbon footprint analysis
        3. Get personalized AI recommendations
        4. Unlock achievements and badges

        ### 💡 Pro Tip
        Track consistently for better AI insights and trend analysis!
        """)
        return

    # Key metrics
    st.subheader("📊 Key Metrics")
    stats = dashboard.get_summary_stats(days)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{stats['total_carbon']:.1f} kg</h3>
            <p>Total CO2 ({selected_period.lower()})</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{stats['total_entries']}</h3>
            <p>Habits Tracked</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{stats['avg_daily']:.1f} kg</h3>
            <p>Avg Daily CO2</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{stats['unique_habits']}</h3>
            <p>Unique Habits</p>
        </div>
        """, unsafe_allow_html=True)

    # AI Insights
    st.subheader("🤖 AI Insights")
    insights = dashboard.get_ai_insights()

    if insights:
        cols = st.columns(len(insights))
        for i, insight in enumerate(insights):
            with cols[i]:
                border = '#ff9a9e' if insight.get('type') == 'achievement' else '#2E8B57'
                st.markdown(f'''
                <div class="insight-card" style="border-left: 4px solid {border};">
                    <h4>{insight['icon']} {insight['title']}</h4>
                    <p>{insight['message']}</p>
                </div>
                ''', unsafe_allow_html=True)
    else:
        st.info("Track more habits to unlock AI insights!")

    # Charts section
    st.subheader("📈 Analytics Dashboard")

    # Timeline chart
    st.plotly_chart(dashboard.create_carbon_timeline(), use_container_width=True)

    # Two-column layout for other charts
    col1, col2 = st.columns(2)

    with col1:
        pie_chart = dashboard.create_habit_breakdown(days)
        if pie_chart:
            st.plotly_chart(pie_chart, use_container_width=True)
        else:
            st.info("Not enough data for habit breakdown chart")

    with col2:
        hourly_chart = dashboard.create_hourly_pattern()
        if hourly_chart:
            st.plotly_chart(hourly_chart, use_container_width=True)
        else:
            st.info("Not enough data for hourly pattern chart")

    # Trend analysis
    trend_chart = dashboard.create_trend_analysis()
    if trend_chart:
        st.plotly_chart(trend_chart, use_container_width=True)

    # Achievements section
    st.subheader("🏆 Achievements")
    achievements_text = dashboard.advisor.get_achievements()
    st.code(achievements_text)

    # Recent activity
    st.subheader("📝 Recent Activity")
    if not dashboard.df.empty:
        recent_df = dashboard.df.head(10)[['timestamp', 'habit_type', 'amount', 'carbon_impact', 'notes']]
        recent_df.columns = ['Time', 'Habit', 'Amount', 'CO2 Impact', 'Notes']
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No recent activity to display")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Made with ❤️ for the planet • <a href='https://github.com/YadavalliSaiBharath/AI_Eco_Advisor'>View on GitHub</a></p>
        <p>Every small action counts toward a sustainable future 🌍</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
