#!/usr/bin/env python3
"""
AI Eco-Advisor: Your Personal Sustainability Companion
A sophisticated AI-powered carbon footprint tracker with personalized recommendations
"""

import sys
import subprocess
import os

# Check for command line arguments
if len(sys.argv) > 1:
    if sys.argv[1] == "--web":
        # Launch web dashboard
        try:
            import streamlit
            print("🌱 Launching AI Eco-Advisor Web Dashboard...")
            print("🌍 Opening in your browser...")
            cmd = [sys.executable, "-m", "streamlit", "run", "web_dashboard.py"]
            subprocess.run(cmd, shell=True)
        except ImportError:
            print("❌ Streamlit not installed. Run: pip install streamlit")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n👋 Web dashboard stopped")
        sys.exit(0)
    elif sys.argv[1] == "--help":
        print("""
AI Eco-Advisor Launcher
========================

Usage:
  python eco_advisor.py          # Terminal interface (default)
  python eco_advisor.py --web    # Web dashboard
  python eco_advisor.py --help   # Show this help

The app automatically saves your data locally in eco_advisor.db
        """)
        sys.exit(0)

import json
import datetime
import sqlite3
import os
from collections import defaultdict
import math
import random
from typing import Dict, List, Tuple

class EcoAdvisor:
    def __init__(self):
        self.db_path = 'eco_advisor.db'
        self.setup_database()
        self.carbon_factors = self.load_carbon_factors()
        self.achievements = self.load_achievements()
        self.user_stats = self.load_user_stats()

    def setup_database(self):
        """Initialize SQLite database for persistent storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create habits table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_type TEXT NOT NULL,
                amount REAL NOT NULL,
                carbon_impact REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            )
        ''')

        # Create achievements table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                achievement_id TEXT NOT NULL,
                unlocked_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(achievement_id)
            )
        ''')

        # Create user_stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                key TEXT PRIMARY KEY,
                value REAL
            )
        ''')

        conn.commit()
        conn.close()

    def load_carbon_factors(self) -> Dict[str, float]:
        """Load comprehensive carbon emission factors"""
        return {
            # Transportation
            'driving_gas': 0.404,      # kg CO2 per km (gas car)
            'driving_electric': 0.053, # kg CO2 per km (electric car)
            'driving_hybrid': 0.167,   # kg CO2 per km (hybrid)
            'bus_km': 0.089,           # kg CO2 per km
            'train_km': 0.041,         # kg CO2 per km
            'flight_short': 0.255,     # kg CO2 per km (<1500km)
            'flight_long': 0.150,      # kg CO2 per km (>1500km)

            # Food & Diet
            'beef_meal': 27.0,         # kg CO2 per kg
            'lamb_meal': 39.0,         # kg CO2 per kg
            'chicken_meal': 6.9,       # kg CO2 per kg
            'pork_meal': 12.0,         # kg CO2 per kg
            'fish_meal': 5.0,          # kg CO2 per kg
            'eggs_meal': 4.8,          # kg CO2 per dozen eggs
            'dairy_meal': 3.2,         # kg CO2 per liter milk
            'plant_meal': 2.0,         # kg CO2 per kg plant-based
            'vegetarian_meal': 3.2,    # kg CO2 per meal

            # Energy & Home
            'electricity_kwh': 0.429,  # kg CO2 per kWh (US average)
            'natural_gas_therm': 5.3,  # kg CO2 per therm
            'heating_oil_gallon': 10.15, # kg CO2 per gallon
            'water_liter': 0.000298,   # kg CO2 per liter

            # Consumption
            'plastic_bottle': 0.083,   # kg CO2 per bottle
            'cotton_tshirt': 5.0,      # kg CO2 per shirt
            'jeans': 33.4,             # kg CO2 per pair
            'smartphone': 70.0,        # kg CO2 per device
            'laptop': 200.0,           # kg CO2 per device

            # Digital & Entertainment
            'streaming_hour': 0.055,   # kg CO2 per hour
            'email_sent': 0.000004,    # kg CO2 per email
            'google_search': 0.000007, # kg CO2 per search
            'video_call_hour': 0.009,  # kg CO2 per hour

            # Waste
            'waste_kg': 0.57,          # kg CO2 per kg waste
            'recycling_saved': -0.5,   # kg CO2 saved per kg recycled
        }

    def load_achievements(self) -> Dict[str, Dict]:
        """Load achievement definitions"""
        return {
            'first_tracking': {
                'name': '🌱 First Steps',
                'description': 'Track your first habit',
                'condition': lambda stats: stats.get('total_entries', 0) >= 1
            },
            'carbon_conscious': {
                'name': '♻️ Carbon Conscious',
                'description': 'Track 10 different habits',
                'condition': lambda stats: stats.get('unique_habits', 0) >= 10
            },
            'week_warrior': {
                'name': '⚡ Week Warrior',
                'description': 'Maintain tracking for 7 days',
                'condition': lambda stats: stats.get('streak_days', 0) >= 7
            },
            'low_impact': {
                'name': '🎯 Low Impact',
                'description': 'Keep weekly footprint under 20kg CO2',
                'condition': lambda stats: stats.get('weekly_avg', float('inf')) < 20
            },
            'eco_explorer': {
                'name': '🗺️ Eco Explorer',
                'description': 'Try 5 different transportation methods',
                'condition': lambda stats: len(stats.get('transport_types', set())) >= 5
            },
            'plant_powered': {
                'name': '🌱 Plant Powered',
                'description': '90% plant-based meals for a week',
                'condition': lambda stats: stats.get('plant_ratio', 0) >= 0.9
            }
        }

    def load_user_stats(self) -> Dict:
        """Load user statistics from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        stats = {}

        # Total entries
        cursor.execute('SELECT COUNT(*) FROM habits')
        stats['total_entries'] = cursor.fetchone()[0]

        # Unique habits
        cursor.execute('SELECT COUNT(DISTINCT habit_type) FROM habits')
        stats['unique_habits'] = cursor.fetchone()[0]

        # Weekly average
        cursor.execute('''
            SELECT AVG(daily_total) FROM (
                SELECT DATE(timestamp) as date, SUM(carbon_impact) as daily_total
                FROM habits
                WHERE timestamp >= date('now', '-7 days')
                GROUP BY DATE(timestamp)
            )
        ''')
        weekly_avg = cursor.fetchone()[0]
        stats['weekly_avg'] = weekly_avg if weekly_avg else 0

        # Current streak
        cursor.execute('''
            SELECT COUNT(DISTINCT DATE(timestamp)) FROM habits
            WHERE timestamp >= date('now', '-30 days')
        ''')
        active_days = cursor.fetchone()[0]
        stats['streak_days'] = active_days

        # Transport types
        cursor.execute('SELECT DISTINCT habit_type FROM habits WHERE habit_type LIKE "%driving%" OR habit_type LIKE "%bus%" OR habit_type LIKE "%train%" OR habit_type LIKE "%flight%"')
        transport_types = {row[0] for row in cursor.fetchall()}
        stats['transport_types'] = transport_types

        # Plant-based ratio
        cursor.execute('''
            SELECT
                SUM(CASE WHEN habit_type LIKE "%plant%" OR habit_type LIKE "%vegetarian%" THEN 1 ELSE 0 END) as plant_meals,
                COUNT(*) as total_meals
            FROM habits
            WHERE habit_type LIKE "%meal%"
            AND timestamp >= date('now', '-7 days')
        ''')
        result = cursor.fetchone()
        plant_meals, total_meals = result
        stats['plant_ratio'] = (plant_meals / total_meals) if total_meals > 0 else 0

        conn.close()
        return stats

    def track_habit(self, habit_type: str, amount: float, notes: str = "") -> str:
        """Track a habit and get AI-powered feedback"""
        if habit_type not in self.carbon_factors:
            return f"❌ I don't have carbon data for '{habit_type}' yet. Available habits: {', '.join(sorted(self.carbon_factors.keys()))}"

        carbon_impact = amount * self.carbon_factors[habit_type]

        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO habits (habit_type, amount, carbon_impact, notes)
            VALUES (?, ?, ?, ?)
        ''', (habit_type, amount, carbon_impact, notes))
        conn.commit()
        conn.close()

        # Update user stats
        self.user_stats = self.load_user_stats()

        # Check for new achievements
        new_achievements = self.check_achievements()

        # Generate AI response
        response = self.generate_ai_feedback(habit_type, amount, carbon_impact)

        if new_achievements:
            response += f"\n\n🏆 New Achievement Unlocked!\n" + "\n".join(f"• {ach}" for ach in new_achievements)

        return response

    def generate_ai_feedback(self, habit_type: str, amount: float, carbon_impact: float) -> str:
        """Generate personalized AI feedback using pattern analysis"""
        # Get historical data for this habit
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT AVG(amount), AVG(carbon_impact), COUNT(*)
            FROM habits
            WHERE habit_type = ?
            AND timestamp >= date('now', '-30 days')
        ''', (habit_type,))
        avg_amount, avg_impact, count = cursor.fetchone()
        conn.close()

        # Personalized feedback based on patterns
        feedback_parts = []

        if carbon_impact > 10:
            feedback_parts.append(f"⚠️  High Impact: {carbon_impact:.1f}kg CO2 is significant!")
        elif carbon_impact < 1:
            feedback_parts.append(f"✅ Low Impact: {carbon_impact:.2f}kg CO2 - great choice!")
        else:
            feedback_parts.append(f"📊 Moderate Impact: {carbon_impact:.1f}kg CO2")

        # Comparison with personal average
        if avg_amount and count > 1:
            if amount > avg_amount * 1.2:
                feedback_parts.append(f"📈 Above average: {amount:.1f} vs your {avg_amount:.1f} average")
            elif amount < avg_amount * 0.8:
                feedback_parts.append(f"📉 Below average: {amount:.1f} vs your {avg_amount:.1f} average")

        # Specific habit advice
        advice = self.get_habit_specific_advice(habit_type, amount, carbon_impact)
        if advice:
            feedback_parts.append(advice)

        # Equivalent comparisons
        equivalents = self.get_carbon_equivalents(carbon_impact)
        if equivalents:
            feedback_parts.append(f"🔄 That's like: {equivalents}")

        return "\n".join(feedback_parts)

    def get_habit_specific_advice(self, habit_type: str, amount: float, carbon_impact: float) -> str:
        """Get tailored advice for specific habit types"""
        advice_map = {
            'driving_gas': [
                "🚗 Consider carpooling, biking, or public transport",
                "🅿️ Combine errands to reduce trips",
                "🔋 Switch to electric or hybrid vehicle"
            ],
            'beef_meal': [
                "🥩 Try 'Meatless Monday' - reduce beef consumption by 90%",
                "🌱 Experiment with plant-based alternatives like lentils or tempeh",
                "🐄 Choose grass-fed or locally sourced beef when possible"
            ],
            'electricity_kwh': [
                "💡 Switch to LED bulbs and unplug unused devices",
                "🌞 Consider solar panels or green energy plans",
                "⚡ Use a smart power strip to eliminate vampire drain"
            ],
            'streaming_hour': [
                "📺 Download content for offline viewing",
                "🎵 Choose lower quality streaming to reduce data usage",
                "📱 Take digital detox breaks"
            ],
            'plastic_bottle': [
                "🚰 Use reusable water bottles and filter systems",
                "🏪 Choose products with minimal plastic packaging",
                "♻️ Support businesses reducing single-use plastics"
            ]
        }

        if habit_type in advice_map:
            return random.choice(advice_map[habit_type])

        # Generic advice for other habits
        if 'meal' in habit_type:
            return "🍽️ Try meal planning to reduce food waste and optimize ingredients"
        elif 'flight' in habit_type:
            return "✈️ Consider train travel for shorter distances, or offset emissions"
        elif 'waste' in habit_type:
            return "🗂️ Start composting and aim for zero waste goals"

        return ""

    def get_carbon_equivalents(self, carbon_kg: float) -> str:
        """Convert carbon footprint to relatable equivalents"""
        equivalents = []

        # Common comparisons
        if carbon_kg >= 27:
            beef_meals = int(carbon_kg / 27)
            equivalents.append(f"{beef_meals} beef meals")
        if carbon_kg >= 0.404:
            km_driving = int(carbon_kg / 0.404)
            equivalents.append(f"{km_driving}km driving")
        if carbon_kg >= 0.055:
            streaming_hours = int(carbon_kg / 0.055)
            equivalents.append(f"{streaming_hours} hours streaming")
        if carbon_kg >= 0.429:
            kwh_electricity = int(carbon_kg / 0.429)
            equivalents.append(f"{kwh_electricity}kWh electricity")

        # Tree absorption (1 tree absorbs ~20kg CO2 per year)
        trees_needed = carbon_kg / 20
        if trees_needed >= 1:
            equivalents.append(f"{trees_needed:.1f} trees needed to offset yearly")
        else:
            days_offset = int(365 / (1 / trees_needed))
            equivalents.append(f"offset by 1 tree in {days_offset} days")

        return " or ".join(equivalents[:2]) if equivalents else ""

    def check_achievements(self) -> List[str]:
        """Check for newly unlocked achievements"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT achievement_id FROM user_achievements')
        unlocked = {row[0] for row in cursor.fetchall()}

        new_achievements = []
        for ach_id, achievement in self.achievements.items():
            if ach_id not in unlocked and achievement['condition'](self.user_stats):
                cursor.execute('INSERT INTO user_achievements (achievement_id) VALUES (?)', (ach_id,))
                new_achievements.append(f"{achievement['name']}: {achievement['description']}")

        conn.commit()
        conn.close()
        return new_achievements

    def get_summary(self, period: str = 'week') -> str:
        """Generate comprehensive summary with AI insights"""
        if period == 'week':
            days = 7
        elif period == 'month':
            days = 30
        else:
            days = 1

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get total carbon and breakdown
        cursor.execute(f'''
            SELECT
                SUM(carbon_impact) as total_carbon,
                COUNT(*) as total_entries,
                COUNT(DISTINCT habit_type) as unique_habits,
                AVG(carbon_impact) as avg_impact
            FROM habits
            WHERE timestamp >= date('now', '-{days} days')
        ''')

        result = cursor.fetchone()
        total_carbon, total_entries, unique_habits, avg_impact = result

        if not total_carbon:
            return f"📊 No data for the past {days} days. Start tracking to see insights!"

        # Get top habits
        cursor.execute(f'''
            SELECT habit_type, SUM(carbon_impact) as impact
            FROM habits
            WHERE timestamp >= date('now', '-{days} days')
            GROUP BY habit_type
            ORDER BY impact DESC
            LIMIT 5
        ''')
        top_habits = cursor.fetchall()

        conn.close()

        # Generate AI insights
        insights = self.generate_insights(total_carbon, top_habits, days, self.user_stats)

        summary = f"""
📊 {period.title()} Summary ({days} days)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💨 Total Carbon Footprint: {total_carbon:.1f}kg CO2
📝 Total Entries: {total_entries}
🎯 Unique Habits Tracked: {unique_habits}
📊 Average Impact per Entry: {avg_impact:.2f}kg CO2

🔥 Top Impact Areas:
"""

        for habit, impact in top_habits:
            percentage = (impact / total_carbon) * 100
            summary += f"• {habit.replace('_', ' ')}: {impact:.1f}kg ({percentage:.1f}%)\n"

        summary += f"\n🤖 AI Insights:\n{insights}"

        return summary

    def generate_insights(self, total_carbon: float, top_habits: List[Tuple], days: int, stats: Dict) -> str:
        """Generate AI-powered insights and recommendations"""
        insights = []

        # Carbon level assessment
        daily_avg = total_carbon / days
        if daily_avg < 5:
            insights.append("🌟 Excellent! Your daily footprint is below the global average of ~16kg CO2.")
        elif daily_avg < 10:
            insights.append("👍 Good job! You're below average but there's room for improvement.")
        elif daily_avg < 20:
            insights.append("⚖️ You're around the global average. Small changes can make a big difference!")
        else:
            insights.append("⚠️ Your footprint is above average. Let's work on high-impact areas.")

        # Top habit analysis
        if top_habits:
            top_habit, top_impact = top_habits[0]
            percentage = (top_impact / total_carbon) * 100
            if percentage > 50:
                insights.append(f"🎯 Focus Area: {top_habit.replace('_', ' ')} dominates your footprint ({percentage:.1f}%). Prioritize reducing this!")
            elif percentage > 25:
                insights.append(f"📈 Key Opportunity: {top_habit.replace('_', ' ')} is a major contributor ({percentage:.1f}%). Small reductions here will help significantly.")

        # Trend analysis
        if stats.get('weekly_avg', 0) > 0 and days == 7:
            change = ((total_carbon / 7) - stats['weekly_avg']) / stats['weekly_avg'] * 100
            if abs(change) > 10:
                direction = "increased" if change > 0 else "decreased"
                insights.append(f"📊 Trend: Your carbon footprint has {direction} by {abs(change):.1f}% compared to your average.")

        # Achievement progress
        unlocked_count = len([ach for ach in self.achievements.keys() if self.achievements[ach]['condition'](stats)])
        total_achievements = len(self.achievements)
        if unlocked_count < total_achievements:
            insights.append(f"🏆 Achievement Progress: {unlocked_count}/{total_achievements} unlocked. Keep tracking to earn more!")

        # Personalized recommendations
        if not insights or len(insights) < 3:
            insights.append("💡 Tip: Track your morning coffee habit - disposable cups have hidden environmental costs!")
            insights.append("🌱 Try a 'plastic-free week' challenge to discover easy sustainable swaps!")

        return "\n".join(f"• {insight}" for insight in insights)

    def get_achievements(self) -> str:
        """Display all achievements and progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT achievement_id FROM user_achievements')
        unlocked = {row[0] for row in cursor.fetchall()}
        conn.close()

        display = "🏆 Your Achievements\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        for ach_id, achievement in self.achievements.items():
            status = "✅" if ach_id in unlocked else "⏳"
            display += f"{status} {achievement['name']}\n   {achievement['description']}\n\n"

        unlocked_count = len(unlocked)
        total_count = len(self.achievements)
        display += f"Progress: {unlocked_count}/{total_count} achievements unlocked"

        return display

    def export_data(self, filename: str = None) -> str:
        """Export data to JSON format"""
        if not filename:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"eco_advisor_export_{timestamp}.json"

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Export habits
        cursor.execute('SELECT * FROM habits ORDER BY timestamp DESC')
        habits_data = []
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            habits_data.append(dict(zip(columns, row)))

        # Export achievements
        cursor.execute('SELECT * FROM user_achievements ORDER BY unlocked_date DESC')
        achievements_data = []
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            achievements_data.append(dict(zip(columns, row)))

        conn.close()

        export_data = {
            'export_date': datetime.datetime.now().isoformat(),
            'habits': habits_data,
            'achievements': achievements_data,
            'user_stats': self.user_stats
        }

        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)

        return f"✅ Data exported to {filename}"

def print_menu():
    """Display main menu"""
    print("\n" + "="*50)
    print("AI Eco-Advisor - Your Sustainability Companion")
    print("="*50)
    print("1. Track a Habit")
    print("2. View Summary (Week)")
    print("3. View Summary (Month)")
    print("4. View Achievements")
    print("5. Export Data")
    print("6. Help")
    print("7. Exit")
    print("="*50)

def print_help():
    """Display help information"""
    help_text = """
AI Eco-Advisor Help
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

What is this?
A smart carbon footprint tracker that learns your habits and provides
personalized sustainability recommendations using AI-powered analysis.

How to Track Habits:
• Choose option 1 and select from available habits
• Enter the amount (km, kWh, meals, etc.)
• Get instant AI feedback and suggestions

Available Habits:
• Transportation: driving_gas, driving_electric, bus_km, train_km, flight_short, flight_long
• Food: beef_meal, chicken_meal, vegetarian_meal, plant_meal, etc.
• Energy: electricity_kwh, natural_gas_therm
• Consumption: plastic_bottle, cotton_tshirt, smartphone
• Digital: streaming_hour, email_sent

Achievements:
Earn badges by reaching sustainability milestones and maintaining good habits.

Pro Tips:
• Track consistently for better AI insights
• Small changes add up - every bit counts!
• Use the AI suggestions to reduce your impact

Need Help?
Your data is stored locally in eco_advisor.db - completely private!
"""
    print(help_text)

def main():
    advisor = EcoAdvisor()
    print("Welcome to AI Eco-Advisor!")
    print("Your AI-powered sustainability companion is ready!")

    while True:
        print_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == '1':
            print("\n📝 Track a Habit")
            print("Available habits:")
            habits = sorted(advisor.carbon_factors.keys())
            for i, habit in enumerate(habits, 1):
                print(f"{i:2d}. {habit}")

            try:
                habit_choice = int(input(f"\nChoose habit (1-{len(habits)}): ")) - 1
                if 0 <= habit_choice < len(habits):
                    habit_type = habits[habit_choice]
                    amount = float(input(f"Enter amount for {habit_type}: "))
                    notes = input("Notes (optional): ").strip()
                    result = advisor.track_habit(habit_type, amount, notes)
                    print(f"\n{result}")
                else:
                    print("❌ Invalid choice.")
            except ValueError:
                print("❌ Please enter valid numbers.")

        elif choice == '2':
            print(advisor.get_summary('week'))

        elif choice == '3':
            print(advisor.get_summary('month'))

        elif choice == '4':
            print(advisor.get_achievements())

        elif choice == '5':
            filename = input("Enter filename (or press Enter for auto-generated): ").strip()
            if not filename:
                filename = None
            result = advisor.export_data(filename)
            print(f"\n{result}")

        elif choice == '6':
            print_help()

        elif choice == '7':
            print("\nThanks for using AI Eco-Advisor!")
            print("Every small action counts toward a sustainable future!")
            break

        else:
            print("❌ Invalid choice. Please select 1-7.")

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
