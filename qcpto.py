import numpy as np
import matplotlib.pyplot as plt

# Define resources, quality, and price ranges
resources = np.arange(1, 5)  # Resources from 1 to 4
quality = np.linspace(39, 64, len(resources))  # Quality values linearly increasing from 40 to 60
prices = np.linspace(4, 5, len(resources))  # Prices increasing from 0.1 to 5

# Calculate utility as quality / price for each resource
utility = quality / prices

# Plotting the graph
plt.figure(figsize=(10, 6))
plt.plot(resources, utility, marker='o', linestyle='-', color='b')
plt.title('Utility vs. Resources')
plt.xlabel('Resources')
plt.ylabel('Utility (Quality / Price)')
plt.grid(True)

# Annotating each point with corresponding (quality, price) values
for i in range(len(resources)):
    plt.text(resources[i], utility[i], f'Q={quality[i]:.1f}, P={prices[i]:.2f}', fontsize=10, ha='right')

plt.show()



quality = np.linspace(39, 64, len(resources))  # Quality values linearly increasing from 40 to 60
#35,52