import pandas as pd
import matplotlib.pyplot as plt
import os

# === CONFIGURATION ===
OUTPUT_DIR = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset"

# Benchmark data
data = {
    "Method": ["Fernet", "AES-CBC", "RSA-2048", "Hybrid (AES + RSA)"],
    "Insert Time (s)": [35.11, 23.29, 510.98, 140.02],
    "Query Time (s)": [36.46, 14.66, 4109.75, 249.24],
    "CPU Usage (%)": [4.7, 12.7, 3.3, 8.6],
    "Cipher Text Size (MB)": [112.7, 39.8, 268.55, 48.96]
}

df = pd.DataFrame(data)

# Ensure the output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Generate and save bar charts for each metric
metrics = ["Insert Time (s)", "Query Time (s)", "CPU Usage (%)", "Cipher Text Size (MB)"]

for metric in metrics:
    plt.figure(figsize=(8, 5))
    plt.bar(df["Method"], df[metric])
    plt.title(f"{metric} by Encryption Method")
    plt.xlabel("Encryption Method")
    plt.ylabel(metric)
    plt.tight_layout()
    plt.grid(axis="y")

    filename = f"{metric.replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'percent')}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(filepath)
    plt.close()

print(f"All charts saved to: {OUTPUT_DIR}")
