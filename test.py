import numpy as np
import matplotlib.pyplot as plt

# Convert dBm to Watts
def dBm_to_W(dBm):
    return 10 ** ((dBm - 30) / 10)  # Convert dBm to Watts

# Convert dB to linear scale
def dB_to_linear(dB):
    return 10 ** (dB / 10)  # Convert dB to a linear ratio

# Transmission function with adjustable bandwidth and channel gain
def transmission_delay(trans_power_mW, bandwidth, data_size, noise_power, channel_gain_dB):
    trans_power_linear = trans_power_mW / 1000  # Convert mW to Watts
    channel_gain_linear = dB_to_linear(channel_gain_dB)  # Convert channel gain to linear

    effective_trans_power = trans_power_linear * channel_gain_linear  # Apply channel gain
    snr = effective_trans_power / noise_power  # Signal-to-noise ratio
    capacity = bandwidth * np.log2(1 + snr)  # Shannon's capacity formula (bps)
    trans_delay = (data_size * 8) / capacity  # Transmission delay in seconds
    return trans_delay * 1e3, capacity  # Return delay in ms and capacity in bps

# Constants
bandwidth = 5e6  # 5 MHz bandwidth
data_size = 200 * 8 * 1024  # 200 kB in bits
trans_power_mW = np.linspace(10, 100, 5)  # Transmission powers from 10 mW to 100 mW

# Noise power in dBm
noise_dBm = -114  # Noise power in dBm
noise_power = dBm_to_W(noise_dBm)  # Convert to watts

# Channel gain in dB
channel_gain_dB = -5  # This value can be adjusted based on expected conditions

# Calculate transmission delays and data rates
trans_delays = []
data_rates = []
for p in trans_power_mW:
    delay, rate = transmission_delay(p, bandwidth, data_size, noise_power, channel_gain_dB)
    trans_delays.append(delay)
    data_rates.append(rate / 1e6)  # Convert data rate to Mbps for easier interpretation

# Plotting
fig, ax1 = plt.subplots(figsize=(10, 6))

# Plotting transmission delay
ax1.plot(trans_power_mW, trans_delays, marker='o', color='b', label='Transmission Delay (ms)')
ax1.set_xlabel("Transmission Power (mW)")
ax1.set_ylabel("Transmission Delay (ms)", color='b')
ax1.tick_params(axis='y', labelcolor='b')
ax1.grid()

# Creating a secondary y-axis for data rate
ax2 = ax1.twinx()  
ax2.plot(trans_power_mW, data_rates, marker='x', color='r', linestyle='--', label='Data Rate (Mbps)')
ax2.set_ylabel("Data Rate (Mbps)", color='r')
ax2.tick_params(axis='y', labelcolor='r')

# Adding titles and legends
plt.title("Transmission Delay and Data Rate vs Transmission Power (5 MHz Bandwidth with Channel Gain)")
ax1.legend(loc='upper left')
ax2.legend(loc='upper right')

plt.show()
