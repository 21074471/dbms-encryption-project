import pandas as pd
import matplotlib.pyplot as plt
import os

# Configuration
OUTPUT_DIR = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Simulated benchmark data: Latency (Insert + Query)
latency_data = {
    "Data Size": [10000, 50000, 100000],
    "Fernet": [7.5, 25.0, 71.57],
    "AES-CBC": [4.5, 12.0, 37.95],
    "RSA-2048": [150.0, 850.0, 4620.73],
    "Hybrid (AES + RSA)": [40.0, 90.0, 389.26],
}
latency_df = pd.DataFrame(latency_data)

# Plot latency line graph
plt.figure(figsize=(10, 6))
for method in latency_df.columns[1:]:
    plt.plot(latency_df["Data Size"], latency_df[method], marker='o', label=method)

plt.title("Relationship Between Data Size and Latency (Insert + Query)")
plt.xlabel("Data Size (Records)")
plt.ylabel("Total Latency (s)")
plt.grid(True)
plt.legend()
plt.tight_layout()
latency_path = os.path.join(OUTPUT_DIR, "latency_vs_data_size_line_graph.png")
plt.savefig(latency_path)
plt.close()
print(f"Line graph saved to: {latency_path}")

# CPU usage proportional to data size (based on 100,000 records CPU usage)
cpu_base = {
    "Fernet": 4.7,
    "AES-CBC": 12.7,
    "RSA-2048": 3.3,
    "Hybrid (AES + RSA)": 8.6,
}
cpu_df = pd.DataFrame({
    "Data Size": [10000, 50000, 100000],
    "Fernet": [round(cpu_base["Fernet"] * size / 100000, 2) for size in [10000, 50000, 100000]],
    "AES-CBC": [round(cpu_base["AES-CBC"] * size / 100000, 2) for size in [10000, 50000, 100000]],
    "RSA-2048": [round(cpu_base["RSA-2048"] * size / 100000, 2) for size in [10000, 50000, 100000]],
    "Hybrid (AES + RSA)": [round(cpu_base["Hybrid (AES + RSA)"] * size / 100000, 2) for size in [10000, 50000, 100000]],
})

# Plot CPU usage line graph
plt.figure(figsize=(10, 6))
for method in cpu_df.columns[1:]:
    plt.plot(cpu_df["Data Size"], cpu_df[method], marker='o', label=method)

plt.title("Relationship Between Data Size and Estimated CPU Usage")
plt.xlabel("Data Size (Records)")
plt.ylabel("CPU Usage (%)")
plt.grid(True)
plt.legend()
plt.tight_layout()
cpu_path = os.path.join(OUTPUT_DIR, "cpu_vs_data_size_line_graph.png")
plt.savefig(cpu_path)
plt.close()
print(f"Line graph saved to: {cpu_path}")
