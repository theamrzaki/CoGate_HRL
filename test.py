import numpy as np
import matplotlib.pyplot as plt

# Generate quality data (fixed by environment)
x = np.linspace(0, 10, 100)
quality = 0.1 * x + 1  # Example price curve (you can adjust the slope here)

# Define a range of prices (you can adjust this)
price = 0.2 * x + 1  # Example price curve (you can adjust the slope here)

# Weight factor for price impact on utility
alpha = 1.0

# Calculate utility: U = Q - alpha * P
utility = quality / price

# Plot the quality graph
plt.figure(figsize=(12, 4))
plt.subplot(1, 3, 1)
plt.plot(x, quality, label='Quality', color='blue')
plt.xlabel('Time or Parameter')
plt.ylabel('Quality')
plt.title('Quality Graph')
plt.grid(True)
plt.legend()

# Plot the price graph
plt.subplot(1, 3, 2)
plt.plot(x, price, label='Price', color='red')
plt.xlabel('Time or Parameter')
plt.ylabel('Price')
plt.title('Price Graph')
plt.grid(True)
plt.legend()

# Plot the utility graph
plt.subplot(1, 3, 3)
plt.plot(x, utility, label='Utility', color='green')
plt.xlabel('Time or Parameter')
plt.ylabel('Utility')
plt.title('Utility Graph')
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.show()
