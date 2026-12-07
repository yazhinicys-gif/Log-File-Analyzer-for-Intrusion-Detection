# Log File Analyzer for Intrusion Detection

## Project Overview
The Log File Analyzer is a beginner-level cybersecurity project developed using Python. It analyzes authentication log files to identify failed login attempts, successful logins, and suspicious IP addresses.

## Objectives
- Analyze system authentication logs.
- Identify failed and successful login attempts.
- Detect IP addresses with repeated login failures.
- Generate security reports automatically.

## Technologies Used
- Python
- Regular Expressions
- CSV Module
- Collections Module
- VS Code

## Features
1. Reads authentication log files.
2. Extracts IP addresses.
3. Counts failed and successful login attempts.
4. Detects suspicious IP addresses based on a defined threshold.
5. Generates CSV and text reports.

## Project Files
- `sample_logs.txt` – Sample authentication logs.
- `log_analyzer.py` – Main Python program.
- `suspicious_ips.csv` – Suspicious IP report.
- `security_report.txt` – Security analysis report.

## How to Run
1. Install Python.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Execute:

```bash
python log_analyzer.py
```

## Sample Result
- Total log entries: 8
- Failed login attempts: 6
- Successful login attempts: 2
- Suspicious IP: 192.168.1.10

## Conclusion
This project demonstrates how Python can be used for basic security log monitoring and suspicious login detection. It provides a simple introduction to security analysis and intrusion detection.

**Note:** This project uses fictional sample logs for educational purposes.
