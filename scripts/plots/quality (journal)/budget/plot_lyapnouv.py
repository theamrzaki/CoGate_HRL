import matplotlib.pyplot as plt
import pandas as pd

# Read the data from CSV
#df = pd.read_csv('sims/test/(U_120)(5m)(-1budget)(Intersection-simple-all-directions)(0.5)([40])/results.csv')
df = pd.read_csv('sims/test/(U_120)(5m)(5budget)(Intersection-simple-all-directions)(0.5)([40])/results.csv')
df = df.sort_values(by='V_lyapnouv ')
# Extracting columns
V_lyapnouv = df['V_lyapnouv ']
avg_awareness_level = df['avg_awareness_level ']
remaining_budget_avg = df['remaining_budget_avg']

# Create figure and axes objects
fig, ax1 = plt.subplots()

# Plot the first dataset
color = 'tab:red'
ax1.set_xlabel('V')
ax1.set_ylabel('Avg Awareness (%)', color=color)
ax1.plot(V_lyapnouv, avg_awareness_level, color=color)
ax1.tick_params(axis='y', labelcolor=color)

# Create a second y-axis sharing the same x-axis
ax2 = ax1.twinx()
color = 'tab:blue'
ax2.set_ylabel('Remaining Budget (%)', color=color)
ax2.plot(V_lyapnouv, remaining_budget_avg, color=color)
ax2.tick_params(axis='y', labelcolor=color)

# Specify the x-axis ticks
x_ticks = V_lyapnouv  # Example ticks, adjust as needed
ax1.set_xticks(x_ticks)
ax1.set_xticklabels(x_ticks)
ax1.grid(which='both')
# Add a title
#plt.title('Relationship between V_lyapnouv, avg_awareness_level, and remaining_budget_avg')

# Show plot
plt.show()