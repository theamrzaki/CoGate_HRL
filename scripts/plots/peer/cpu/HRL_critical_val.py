import matplotlib.pyplot as plt
import numpy as np

# Data
worker_id = [0, 1, 2, 3, 4, 5]
total_bid = [0, 3.0, 0, 1.5, 0, 1.5]
total_payment = [0, 3.01171875, 0, 3.0, 0, 3.0]

# Bar width
bar_width = 0.35

# X-axis positions
x = np.arange(len(worker_id))

# Create the bar plot
fig, ax = plt.subplots()
bar1 = ax.bar(x - bar_width/2, total_bid, bar_width, label='Total Bid')
bar2 = ax.bar(x + bar_width/2, total_payment, bar_width, label='Total Payment')

# Add labels and title
ax.set_xlabel('Worker ID')
ax.set_ylabel('Values')
ax.set_title('Total Bid and Total Payment per Worker')
ax.set_xticks(x)
ax.set_xticklabels(worker_id)
ax.legend()

# Show the plot
plt.show()
