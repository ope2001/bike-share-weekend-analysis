import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

def analyze_weekend_weekday(file_path, weeks=5):
    """
    Analyze bike share ridership comparing weekends vs weekdays
    """
    
    # Read the CSV file
    print(f"Reading file: {file_path}")
    print("This may take a moment for large files...")
    df = pd.read_csv(file_path)
    
    # Convert Start Time to datetime
    df['Start Time'] = pd.to_datetime(df['Start Time'])
    
    # Extract day of week (0=Monday, 6=Sunday)
    df['day_of_week'] = df['Start Time'].dt.dayofweek
    df['date'] = df['Start Time'].dt.date
    df['week'] = df['Start Time'].dt.isocalendar().week
    df['year'] = df['Start Time'].dt.year
    
    # Classify as weekend or weekday
    df['is_weekend'] = df['day_of_week'].isin([5, 6])  # Saturday=5, Sunday=6
    df['day_type'] = df['is_weekend'].map({True: 'Weekend', False: 'Weekday'})
    
    # Convert duration to minutes for easier reading
    df['duration_minutes'] = df['Trip  Duration'] / 60
    
    # Filter to last N weeks
    latest_date = df['Start Time'].max()
    earliest_date = latest_date - pd.Timedelta(weeks=weeks, unit='W')
    df_filtered = df[df['Start Time'] >= earliest_date].copy()
    
    print(f"\nAnalyzing data from {earliest_date.date()} to {latest_date.date()}")
    print(f"Total trips in period: {len(df_filtered):,}")
    
    # Summary statistics
    weekend_data = df_filtered[df_filtered['is_weekend']]
    weekday_data = df_filtered[~df_filtered['is_weekend']]
    
    print("\n" + "="*60)
    print("WEEKEND vs WEEKDAY COMPARISON")
    print("="*60)
    
    # Trip counts
    weekend_trips = len(weekend_data)
    weekday_trips = len(weekday_data)
    total_trips = len(df_filtered)
    
    print(f"\n📊 TRIP COUNTS:")
    print(f"  Weekend (Sat+Sun)  : {weekend_trips:,} trips ({weekend_trips/total_trips*100:.1f}%)")
    print(f"  Weekday (Mon-Fri)  : {weekday_trips:,} trips ({weekday_trips/total_trips*100:.1f}%)")
    
    if weekday_trips > 0:
        diff_pct = ((weekend_trips - weekday_trips) / weekday_trips) * 100
        if diff_pct > 0:
            print(f"  → Weekends have {abs(diff_pct):.1f}% MORE trips than weekdays")
        else:
            print(f"  → Weekdays have {abs(diff_pct):.1f}% MORE trips than weekends")
    
    # Average trip duration
    weekend_avg_duration = weekend_data['duration_minutes'].mean()
    weekday_avg_duration = weekday_data['duration_minutes'].mean()
    
    print(f"\n⏱️  AVERAGE TRIP DURATION:")
    print(f"  Weekend: {weekend_avg_duration:.1f} minutes")
    print(f"  Weekday: {weekday_avg_duration:.1f} minutes")
    
    # Daily averages
    weekend_days = df_filtered[df_filtered['is_weekend']]['date'].nunique()
    weekday_days = df_filtered[~df_filtered['is_weekend']]['date'].nunique()
    
    print(f"\n📅 DAILY AVERAGES:")
    print(f"  Weekend: {weekend_trips/weekend_days:.0f} trips/day ({weekend_days} days)")
    print(f"  Weekday: {weekday_trips/weekday_days:.0f} trips/day ({weekday_days} days)")
    
    # User type breakdown
    print(f"\n👥 USER TYPE BREAKDOWN:")
    user_breakdown = df_filtered.groupby(['day_type', 'User Type']).size().unstack(fill_value=0)
    print(user_breakdown)
    
    # Best and worst days
    daily_counts = df_filtered.groupby('date').size().sort_values(ascending=False)
    print(f"\n🏆 BEST DAYS:")
    for i, (date, count) in enumerate(daily_counts.head(3).items(), 1):
        day_name = pd.Timestamp(date).strftime('%A')
        print(f"  {i}. {date} ({day_name}): {count:,} trips")
    
    print(f"\n📉 SLOWEST DAYS:")
    for i, (date, count) in enumerate(daily_counts.tail(3).items(), 1):
        day_name = pd.Timestamp(date).strftime('%A')
        print(f"  {i}. {date} ({day_name}): {count:,} trips")
    
    # Create visualizations
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle(f'Bike Share Analysis: Last {weeks} Weeks', fontsize=16, fontweight='bold')
    
    # Plot 1: Weekend vs Weekday total trips
    ax1 = axes[0, 0]
    day_type_counts = df_filtered['day_type'].value_counts()
    colors = ['#FF6B6B' if x == 'Weekend' else '#4ECDC4' for x in day_type_counts.index]
    day_type_counts.plot(kind='bar', ax=ax1, color=colors)
    ax1.set_title('Total Trips: Weekend vs Weekday', fontweight='bold')
    ax1.set_ylabel('Number of Trips')
    ax1.set_xlabel('')
    ax1.tick_params(axis='x', rotation=0)
    for i, v in enumerate(day_type_counts):
        ax1.text(i, v, f'{v:,}', ha='center', va='bottom')
    
    # Plot 2: Daily trip counts over time
    ax2 = axes[0, 1]
    daily_trips = df_filtered.groupby(['date', 'day_type']).size().reset_index(name='trips')
    for day_type in ['Weekend', 'Weekday']:
        data = daily_trips[daily_trips['day_type'] == day_type]
        color = '#FF6B6B' if day_type == 'Weekend' else '#4ECDC4'
        ax2.plot(data['date'], data['trips'], marker='o', label=day_type, color=color, linewidth=2)
    ax2.set_title('Daily Trip Counts Over Time', fontweight='bold')
    ax2.set_ylabel('Number of Trips')
    ax2.set_xlabel('Date')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
    
    # Plot 3: Average duration comparison
    ax3 = axes[1, 0]
    duration_avg = df_filtered.groupby('day_type')['duration_minutes'].mean()
    colors = ['#FF6B6B' if x == 'Weekend' else '#4ECDC4' for x in duration_avg.index]
    duration_avg.plot(kind='bar', ax=ax3, color=colors)
    ax3.set_title('Average Trip Duration', fontweight='bold')
    ax3.set_ylabel('Minutes')
    ax3.set_xlabel('')
    ax3.tick_params(axis='x', rotation=0)
    for i, v in enumerate(duration_avg):
        ax3.text(i, v, f'{v:.1f}', ha='center', va='bottom')
    
    # Plot 4: Trips by day of week
    ax4 = axes[1, 1]
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df_filtered['day_name'] = df_filtered['day_of_week'].map(dict(enumerate(day_names)))
    dow_counts = df_filtered.groupby('day_name').size().reindex(day_names)
    colors = ['#FF6B6B' if day in ['Saturday', 'Sunday'] else '#4ECDC4' for day in day_names]
    dow_counts.plot(kind='bar', ax=ax4, color=colors)
    ax4.set_title('Trips by Day of Week', fontweight='bold')
    ax4.set_ylabel('Number of Trips')
    ax4.set_xlabel('')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    output_file = 'weekend_weekday_analysis.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n📊 Chart saved as: {output_file}")
    plt.show()
    
    # Export summary to CSV
    summary_data = {
        'Metric': [
            'Total Trips (Weekend)',
            'Total Trips (Weekday)',
            'Avg Duration (Weekend)',
            'Avg Duration (Weekday)',
            'Daily Avg (Weekend)',
            'Daily Avg (Weekday)'
        ],
        'Value': [
            weekend_trips,
            weekday_trips,
            f"{weekend_avg_duration:.1f} min",
            f"{weekday_avg_duration:.1f} min",
            f"{weekend_trips/weekend_days:.0f}",
            f"{weekday_trips/weekday_days:.0f}"
        ]
    }
    summary_df = pd.DataFrame(summary_data)
    csv_file = 'weekend_weekday_summary.csv'
    summary_df.to_csv(csv_file, index=False)
    print(f"📄 Summary saved as: {csv_file}")
    
    print("\n" + "="*60)
    print("Analysis complete!")

# Run the analysis
if __name__ == "__main__":
    analyze_weekend_weekday("Bike share ridership 2024-08.csv", weeks=5)