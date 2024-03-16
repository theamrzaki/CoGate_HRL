import pandas as pd
from io import StringIO
import matplotlib.pyplot as plt
import numpy as np

# List of file paths for each module
file_paths = {
        "optimal" :"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/test/(U_120)(5m)(5budget)(RoundPostive-small-0.5)(0.5)([20])/[A_01]/(DELAY_PERCEPTION_QUALITY_UTILITY)/user_report.csv",

     "random" :"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/test/(U_120)(5m)(5budget)(RoundPostive-small-0.5)(0.5)([20])/[A_01]/(DELAY_PERCEPTION_QUALITY_UTILITY_random_scheule_budget)/user_report.csv",
    "50%" :"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/test/(U_120)(5m)(5budget)(RoundPostive-small-0.5)(0.5)([20])/[A_01]/(DELAY_PERCEPTION_QUALITY_UTILITY_limit_50percent)/user_report.csv",

    "QMIX" :"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/test/(U_120)(5m)(5budget)(RoundPostive-small-0.5)(0.5)([20])/[A_01]/(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)/user_report.csv"
}
   
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 12))
ax2.set_xticklabels(file_paths.keys())
ax1.set_xticklabels(file_paths.keys())


# Calculate the center positions for each set of bars
centers = np.arange(4)
ax1.set_xticks(centers)
ax2.set_xticks(centers)

module_i = 0
for module,f in file_paths.items():
    # Read CSV data into a DataFrame
    df = pd.read_csv(f)
    df = df.sort_values(by='init_budget')
    # Calculate gain-to-budget ratio
    df["consumed"] = ((df['init_budget'] - df['reserved_budget']) / df['init_budget'])*100
    df['gain_to_budget_ratio'] = (df['avg_awareness_level'] / (df["consumed"])) *100
    # Apply the modification to ensure the values are bounded by 100%
    df['consumed'] = df['consumed'].apply(lambda x: min(x, 100))
    df['gain_to_budget_ratio'] = df['gain_to_budget_ratio'].apply(lambda x: min(x, 100))

    df['user_id'] = range(10)

    avg_init_budget = df['init_budget'].mean()
    avg_reserved_budget = df['reserved_budget'].mean()
    avg_avg_awareness_level = df['avg_awareness_level'].mean()
    avg_gain_to_budget_ratio = df['gain_to_budget_ratio'].mean()

    grouped_df = df.groupby('init_budget')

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
        bar_width = 0.2
        ax.bar(module_i - 0.5 * bar_width, avg_init_budget, width=0.2, label='Init Budget', color='lightblue')
        ax.bar(module_i - 0.5 * bar_width, avg_reserved_budget, width=0.2, label='Reserved Budget', color='blue')
        ax.set_ylim(0, 10)
        ax.set_ylabel('Budget')
        

        ax4 = ax.twinx()
        ax4.bar(module_i + 0.5 * bar_width, avg_avg_awareness_level, width=0.2, label='Awareness Level', color='green')
        ax4.bar(module_i + 1.5 * bar_width, avg_gain_to_budget_ratio, width=0.2, label='Gain to Budget Ratio', color='orange')

        ax4.set_ylim(0, 100)
        ax4.legend(loc='upper right')

        i+=1
    module_i +=1


ax4.set_ylabel('ROI / Avg Awareness / Ratio')


ax1.set_title("Budget=2")
ax2.set_title("Budget=9")

plt.show()
