import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import datetime

# Generate synthetic dataset
states = {
    'Northern': ['Punjab', 'Haryana', 'Delhi', 'Uttar Pradesh'],
    'Southern': ['Tamil Nadu', 'Karnataka', 'Kerala', 'Andhra Pradesh'],
    'Eastern': ['West Bengal', 'Odisha', 'Bihar', 'Jharkhand'],
    'Western': ['Maharashtra', 'Gujarat', 'Rajasthan', 'Madhya Pradesh'],
    'Northeastern': ['Assam', 'Meghalaya', 'Tripura', 'Mizoram']
}

# Monthly data from Jan 2019 to Dec 2020
dates = pd.date_range(start='2019-01-01', end='2020-12-05', freq='MS')
data = []

np.random.seed(42)

for region, region_states in states.items():
    for state in region_states:
        for date in dates:
            # Base consumption
            base = np.random.normal(loc=5000, scale=500)
            
            # Seasonal variation (higher in summer: May-July)
            month = date.month
            if month in [5, 6, 7]:
                base *= 1.25
            elif month in [11, 12, 1]:
                base *= 0.85
                
            # COVID lockdown impact (March 2020 to June 2020)
            if date.year == 2020 and month in [4, 5]:
                base *= 0.6  # Severe drop in peak lockdown
            elif date.year == 2020 and month in [3, 6]:
                base *= 0.8  # Partial impact
                
            # Recovery (July 2020 onwards)
            if date.year == 2020 and month >= 7:
                base *= np.random.uniform(0.95, 1.05) # Catching up
                
            # Add state specific multiplier based on industrialization/population
            if state in ['Maharashtra', 'Gujarat', 'Tamil Nadu']:
                base *= 1.8 # highly industrialized
            elif state in ['Uttar Pradesh']:
                base *= 1.5 # high population
            elif region == 'Northeastern':
                base *= 0.25 # lower consumption
                
            data.append({
                'Date': date,
                'State': state,
                'Region': region,
                'Consumption_MU': base
            })

df = pd.DataFrame(data)
df.to_csv('electricity_data_2019_2020.csv', index=False)

# Set style
sns.set_theme(style="whitegrid")

# 1. Trend analysis line chart
plt.figure(figsize=(14, 7))
monthly_trend = df.groupby('Date')['Consumption_MU'].sum().reset_index()
plt.plot(monthly_trend['Date'], monthly_trend['Consumption_MU'], marker='o', linewidth=2.5, color='#1f77b4')
plt.title('Overall Monthly Electricity Consumption in India (2019-2020)', fontsize=16)
plt.xlabel('Date', fontsize=12)
plt.ylabel('Total Consumption (Million Units)', fontsize=12)
plt.axvspan(pd.to_datetime('2020-03-24'), pd.to_datetime('2020-06-30'), color='red', alpha=0.2, label='COVID-19 Lockdown Period')
plt.legend()
plt.tight_layout()
plt.savefig('overall_trend.png', dpi=300)
plt.close()

# 2. Regional comparison bar chart
plt.figure(figsize=(12, 6))
regional_total = df.groupby('Region')['Consumption_MU'].mean().reset_index().sort_values(by='Consumption_MU', ascending=False)
sns.barplot(x='Region', y='Consumption_MU', data=regional_total, palette='viridis')
plt.title('Average Monthly Electricity Consumption by Region (2019-2020)', fontsize=16)
plt.xlabel('Region', fontsize=12)
plt.ylabel('Average Consumption (Million Units)', fontsize=12)
plt.tight_layout()
plt.savefig('regional_comparison.png', dpi=300)
plt.close()

# 3. Heatmap for state-wise consumption
plt.figure(figsize=(14, 10))
state_monthly = df.pivot_table(index='State', columns=df['Date'].dt.strftime('%Y-%m'), values='Consumption_MU')
# Sort states by total consumption
state_monthly['Total'] = state_monthly.sum(axis=1)
state_monthly = state_monthly.sort_values('Total', ascending=False).drop('Total', axis=1)

sns.heatmap(state_monthly, cmap='YlGnBu', annot=False, linewidths=.5)
plt.title('Heatmap of State-wise Monthly Electricity Consumption (2019-2020)', fontsize=16)
plt.xlabel('Month', fontsize=12)
plt.ylabel('State', fontsize=12)
plt.tight_layout()
plt.savefig('state_heatmap.png', dpi=300)
plt.close()

print("Dataset and graphs generated successfully.")
