import os
import pandas as pd
import matplotlib.pyplot as plt

# Function to read and process data for a given folder
def read_and_process_data(folder_path, scheme):
    file_path = os.path.join(folder_path, f'{scheme}/result_each_step.csv')
    df = pd.read_csv(file_path)
    return df

# Root path for all folders
root_path = '/home/zaki/Desktop/Projects/PlatoonMigrate/sims/14jan-bugdet-fixed7/(U_120)(5.0m)(7budget)(RoundPostive-small-0.5)(0.5)([20])/'

# List of subfolders (folders A_01, A_02, etc.)
subfolders = ["[A_"+str(i)+"]" for i in range(25,43)]  # Add more subfolders as needed

# List of schemes and their display names
schemes = ["(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)", 
           "(DELAY_PERCEPTION_QUALITY_UTILITY)",
           "(DELAY_PERCEPTION_QUALITY_UTILITY_limit_50percent)",
           "(DELAY_PERCEPTION_QUALITY_UTILITY_random_scheule_budget)"]

scheme_display_names = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)": "VDN",
    "(DELAY_PERCEPTION_QUALITY_UTILITY)": "opti",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_limit_50percent)": "opti 50%",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_random_scheule_budget)": "opti-Random Budget"
}

# Initialize lists to store dataframes for each scheme
dfs_avg_awareness = {scheme: [] for scheme in schemes}
dfs_sum_budgets = {scheme: [] for scheme in schemes}

# Process data for each subfolder and store the data in lists
for subfolder in subfolders:
    folder_path = os.path.join(root_path, subfolder)
    
    for scheme in schemes:
        df = read_and_process_data(folder_path, scheme)
        dfs_avg_awareness[scheme].append(df['avg_awareness_level'])
        dfs_sum_budgets[scheme].append(df['Sum_Budgets'])

# Calculate the average across all subfolders for each scheme
avg_awareness = {scheme: pd.concat(dfs_avg_awareness[scheme], axis=1).mean(axis=1) for scheme in schemes}
sum_budgets = {scheme: pd.concat(dfs_sum_budgets[scheme], axis=1).mean(axis=1) for scheme in schemes}

# Plotting
plt.figure(figsize=(12, 6))

# Plotting avg_awareness_level
plt.subplot(2, 1, 1)
for scheme in schemes:
    plt.plot(df['time_step '], avg_awareness[scheme], label=f'{scheme_display_names[scheme]}')
plt.xlabel('Time Step')
plt.ylabel('Average Awareness Level')
plt.legend()

# Plotting Sum_Budgets
plt.subplot(2, 1, 2)
for scheme in schemes:
    plt.plot(df['time_step '], sum_budgets[scheme], label=f'{scheme_display_names[scheme]}')
plt.xlabel('Time Step')
plt.ylabel('Sum of Budgets')
plt.legend()

plt.tight_layout()
plt.show()
