
import re
import csv
from collections import Counter

# Read the log file
log_file = "sample_logs.txt"

failed_attempts = Counter()
successful_attempts = Counter()

print("========== LOG FILE ANALYZER ==========")

with open(log_file, "r") as file:
    logs = file.readlines()

# Analyze each log entry
for line in logs:

    ip_match = re.search(r'from (\d+\.\d+\.\d+\.\d+)', line)

    if ip_match:
        ip = ip_match.group(1)

        if "Failed password" in line:
            failed_attempts[ip] += 1

        elif "Accepted password" in line:
            successful_attempts[ip] += 1

# Display results
print("\nFailed Login Attempts:")

for ip, count in failed_attempts.items():
    print(ip, ":", count)

print("\nSuccessful Login Attempts:")

for ip, count in successful_attempts.items():
    print(ip, ":", count)

# Detect suspicious IP addresses
threshold = 3

suspicious_ips = {
    ip: count
    for ip, count in failed_attempts.items()
    if count >= threshold
}

print("\nSuspicious IP Addresses:")

if suspicious_ips:
    for ip, count in suspicious_ips.items():
        print(ip, ":", count, "failed attempts")
else:
    print("No suspicious activity detected.")

# Export suspicious IPs to CSV
with open("suspicious_ips.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["IP Address", "Failed Attempts"])

    for ip, count in suspicious_ips.items():
        writer.writerow([ip, count])

# Generate security report
with open("security_report.txt", "w") as report:
    report.write("LOG FILE ANALYSIS REPORT\n")
    report.write("========================\n")
    report.write(f"Total log entries: {len(logs)}\n")
    report.write(f"Failed login attempts: {sum(failed_attempts.values())}\n")
    report.write(f"Successful login attempts: {sum(successful_attempts.values())}\n")
    report.write("\nSuspicious IP Addresses:\n")

    for ip, count in suspicious_ips.items():
        report.write(f"{ip} - {count} failed attempts\n")

print("\nCSV file and Security Report generated successfully!")
