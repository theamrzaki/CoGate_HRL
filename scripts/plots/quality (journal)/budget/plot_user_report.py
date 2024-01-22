import pandas as pd
from io import StringIO
import matplotlib.pyplot as plt
import numpy as np

# Read CSV data into a DataFrame
df = pd.read_csv("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/test/(U_120)(5m)(5budget)(RoundPostive-small-0.5)(0.5)([20])/[A_01]/(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)/user_report.csv")
df = df.sort_values(by='init_budget')
# Calculate gain-to-budget ratio
df["consumed"] = ((df['init_budget'] - df['reserved_budget']) / df['init_budget'])*100
df['gain_to_budget_ratio'] = (df['avg_awareness_level'] / (df["consumed"])) *100
# Apply the modification to ensure the values are bounded by 100%
df['consumed'] = df['consumed'].apply(lambda x: min(x, 100))
df['gain_to_budget_ratio'] = df['gain_to_budget_ratio'].apply(lambda x: min(x, 100))

df['user_id'] = range(10)



# Plotting
fig, ax1 = plt.subplots(figsize=(12, 6))

# Plotting init_budget, reserved_budget, gain_to_budget_ratio for each user
ax1.bar(df['user_id'], df['init_budget'], width=0.2, label='init_budget',color="lightblue")
ax1.bar(df['user_id'], df['reserved_budget'], width=0.2, label='reserved_budget',color="blue")
ax1.set_xlabel('User ID')
ax1.set_ylabel('Budget')
ax1.legend(loc='upper left')
ax1.set_ylim(0, 9)


ax2 = ax1.twinx()
ax2.bar(df['user_id'] + 0.2, df['avg_awareness_level'], color='green', width=0.2, label='avg_awareness_level')
ax2.bar(df['user_id'] + 0.2*2, df['gain_to_budget_ratio'], color='orange', width=0.2, label='gain_to_budget_ratio')

ax2.set_ylabel('avg_awareness_level', color='green')
ax2.tick_params(axis='y', labelcolor='green')
ax2.legend(loc='upper right')
ax2.set_ylim(0, 100)

df.replace([np.inf, -np.inf], np.nan, inplace=True)

avg_init_budget = df['init_budget'].mean()
avg_reserved_budget = df['reserved_budget'].mean()
avg_avg_awareness_level = df['avg_awareness_level'].mean()
avg_gain_to_budget_ratio = df['gain_to_budget_ratio'].mean()
plt.title('Budget and Gain-to-Budget Ratio for Each User')
plt.show()

"""
fig, ax3 = plt.subplots(figsize=(12, 6))
avg_init_budget = df['init_budget'].mean()
avg_reserved_budget = df['reserved_budget'].mean()
avg_avg_awareness_level = df['avg_awareness_level'].mean()
avg_gain_to_budget_ratio = df['gain_to_budget_ratio'].mean()
# Plot averages on ax3
ax3.bar(0, avg_init_budget, width=0.2, label='Avg Init Budget', color='lightblue')
ax3.bar(0, avg_reserved_budget, width=0.2, label='Avg Reserved Budget', color='blue')
ax3.set_ylim(0, 10)
ax4 = ax3.twinx()
ax4.bar(0.2, avg_avg_awareness_level, width=0.2, label='Avg Avg Awareness Level', color='green')
ax4.bar(0.4, avg_gain_to_budget_ratio, width=0.2, label='Avg Gain to Budget Ratio', color='orange')

ax4.set_ylim(0, 100)
ax4.set_ylabel('Budget / Avg Awareness / Ratio')
ax4.legend(loc='upper left')

plt.title('Budget and Gain-to-Budget Ratio for Each User')
plt.show()
"""


grouped_df = df.groupby('init_budget')
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 12))

i=0
# Plotting for each budget value
for budget, sub_df in grouped_df:
    if i ==0:
        ax = ax1
    else:
        ax = ax2
    avg_init_budget = sub_df['init_budget'].mean()
    avg_reserved_budget = sub_df['reserved_budget'].mean()
    avg_avg_awareness_level = sub_df['avg_awareness_level'].mean()
    avg_gain_to_budget_ratio = sub_df['gain_to_budget_ratio'].mean()

    # Plot averages on ax3
    ax.bar(0, avg_init_budget, width=0.2, label='Avg Init Budget', color='lightblue')
    ax.bar(0, avg_reserved_budget, width=0.2, label='Avg Reserved Budget', color='blue')
    ax.set_ylim(0, 10)
    ax4 = ax.twinx()
    ax4.bar(0.2, avg_avg_awareness_level, width=0.2, label='Avg Avg Awareness Level', color='green')
    ax4.bar(0.4, avg_gain_to_budget_ratio, width=0.2, label='Avg Gain to Budget Ratio', color='orange')

    ax4.set_ylim(0, 100)
    ax4.set_ylabel('Budget / Avg Awareness / Ratio')
    ax4.legend(loc='upper right')

    i+=1
plt.title('Budget and Gain-to-Budget Ratio for Each User')
plt.show()