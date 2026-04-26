# -*- coding: utf-8 -*-
"""
Created on Sun Apr 26 17:10:25 2026

@author: shash
"""

import pandas as pd
import matplotlib.pyplot as plt

# FIX: No header row, single column
df = pd.read_csv(r"C:\Users\shash\Downloads\Verbrauch-Lastgang.csv", header=None, names=['load'])
n = len(df)

if n == 35040:
    days, leap = 365, False
elif n == 35136:
    days, leap = 366, True
else:
    raise ValueError(f"CSV length must be 35040 or 35136 rows. Got {n}")

# Generate 15-min datetime index
dummy_year = 2000 if leap else 2001
df.index = pd.date_range(start=f'{dummy_year}-01-01 00:00', periods=n, freq='15min')

# Add time columns
df['hour'] = df.index.hour
df['minute'] = df.index.minute
df['time_slot'] = df['hour'] + df['minute'] / 60
df['month'] = df.index.month
df['weekday'] = df.index.dayofweek

# Quick sanity check
print("Start:", df.index[0])
print("End:", df.index[-1])
print("Total rows:", len(df))

# --- Average load profile for whole year (15-min resolution) ---
avg_15min_year = df.groupby('time_slot')['load'].mean()

plt.figure(figsize=(12, 6))
plt.plot(avg_15min_year.index, avg_15min_year.values, linewidth=1.5)
plt.xlabel('Hour of Day')
plt.ylabel('Load (kW)')
plt.title('Average 15-Min Load Profile - Whole Year')
plt.xticks(range(0, 24, 2))
plt.xlim(0, 24)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# --- Seasonal profiles ---
seasons = {
    "Winter": [12, 1, 2],
    "Spring": [3, 4, 5],
    "Summer": [6, 7, 8],
    "Autumn": [9, 10, 11]
}

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for i, (season, months) in enumerate(seasons.items()):
    df_season = df[df['month'].isin(months)]
    avg_load = df_season.groupby('time_slot')['load'].mean()
    
    axes[i].plot(avg_load.index, avg_load.values, linewidth=1.5)
    axes[i].set_title(f'{season}')
    axes[i].set_xlabel('Hour of Day')
    axes[i].set_ylabel('Load (kW)')
    axes[i].set_xticks(range(0, 24, 2))
    axes[i].set_xlim(0, 24)
    axes[i].grid(True, alpha=0.3)

plt.suptitle('Average 15-Min Load Profile by Season', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

# --- Weekday vs Weekend comparison ---
df['is_weekend'] = df['weekday'] >= 5

avg_weekday = df[~df['is_weekend']].groupby('time_slot')['load'].mean()
avg_weekend = df[df['is_weekend']].groupby('time_slot')['load'].mean()

plt.figure(figsize=(12, 6))
plt.plot(avg_weekday.index, avg_weekday.values, label='Weekday', linewidth=1.5)
plt.plot(avg_weekend.index, avg_weekend.values, label='Weekend', linewidth=1.5)
plt.xlabel('Hour of Day')
plt.ylabel('Load (kW)')
plt.title('Average 15-Min Load Profile - Weekday vs Weekend')
plt.xticks(range(0, 24, 2))
plt.xlim(0, 24)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.show()

# --- Monthly heatmap-style view ---
df['day_of_year'] = df.index.dayofyear

# Pivot: rows = time slots, columns = days
pivot = df.pivot_table(values='load', index='time_slot', columns='day_of_year', aggfunc='mean')

plt.figure(figsize=(16, 6))
plt.imshow(pivot.values, aspect='auto', cmap='hot', origin='lower',
           extent=[1, days, 0, 24])
plt.colorbar(label='Load (kW)')
plt.xlabel('Day of Year')
plt.ylabel('Hour of Day')
plt.title('Load Heatmap - 15-Min Resolution')
plt.yticks(range(0, 25, 4))
plt.tight_layout()
plt.show()

# --- Summary statistics ---
print("\n--- Load Profile Summary ---")
print(f"Peak load: {df['load'].max():.2f} kW")
print(f"Min load: {df['load'].min():.2f} kW")
print(f"Average load: {df['load'].mean():.2f} kW")
print(f"Total energy: {df['load'].sum() * 0.25:.2f} kWh")  # 15 min = 0.25 hours
