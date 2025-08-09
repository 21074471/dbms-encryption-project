import csv
import matplotlib.pyplot as plt
import datetime

# Debugging: Check CSV headers
with open("benchmark_results.csv", newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    print(reader.fieldnames)  # This will print all the column names in the CSV

# Load data
methods = []
encrypt_times = []
decrypt_times = []
sizes = []
insert_times = []
query_times = []

# Load the CSV data and ensure columns exist
with open("benchmark_results.csv", newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        methods.append(row['Method'])
        encrypt_times.append(float(row['Avg Encrypt Time (s)']))
        decrypt_times.append(float(row['Avg Decrypt Time (s)']))
        sizes.append(int(row['Avg Cipher Size (B)']))
        insert_times.append(float(row['Avg Insert Time (s)']))  # New field for insert time
        query_times.append(float(row['Avg Query Time (s)']))  # New field for query time

# Create timestamp for file names to avoid overwriting
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# Plot encryption times
plt.figure(figsize=(8, 5))
plt.bar(methods, encrypt_times, color='skyblue')
plt.title("Average Encryption Time")
plt.ylabel("Time (seconds)")
plt.xlabel("Encryption Method")
plt.grid(axis='y')
plt.savefig(f"encryption_time_{timestamp}.png")
plt.show()

# Plot decryption times
plt.figure(figsize=(8, 5))
plt.bar(methods, decrypt_times, color='salmon')
plt.title("Average Decryption Time")
plt.ylabel("Time (seconds)")
plt.xlabel("Encryption Method")
plt.grid(axis='y')
plt.savefig(f"decryption_time_{timestamp}.png")
plt.show()

# Plot cipher size
plt.figure(figsize=(8, 5))
plt.bar(methods, sizes, color='limegreen')
plt.title("Average Encrypted Data Size")
plt.ylabel("Size (bytes)")
plt.xlabel("Encryption Method")
plt.grid(axis='y')
plt.savefig(f"cipher_size_{timestamp}.png")
plt.show()

# Plot Insert Times Comparison (New)
plt.figure(figsize=(8, 5))
plt.bar(methods, insert_times, color='skyblue')
plt.title("Insert Time Comparison")
plt.ylabel("Time (seconds)")
plt.xlabel("Method")
plt.grid(axis='y')
plt.savefig(f"insert_time_comparison_{timestamp}.png")
plt.show()

# Plot Query Times Comparison (New)
plt.figure(figsize=(8, 5))
plt.bar(methods, query_times, color='salmon')
plt.title("Query Time Comparison")
plt.ylabel("Time (seconds)")
plt.xlabel("Method")
plt.grid(axis='y')
plt.savefig(f"query_time_comparison_{timestamp}.png")
plt.show()
