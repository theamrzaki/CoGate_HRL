import psutil

# Get the current process
process = psutil.Process()

# Get the CPU affinity (list of CPUs the process can run on)
cpu_affinity = process.cpu_affinity()

# Get the current CPU the process is running on
current_cpu = process.cpu_num()

print(f"CPU affinity: {cpu_affinity}")
print(f"Current CPU: {current_cpu}")
