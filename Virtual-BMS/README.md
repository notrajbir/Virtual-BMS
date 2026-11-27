
# Virtual Battery Management System (BMS)

A software-based 4S Lithium-ion Battery Management System simulation developed using C++ and Python.

## Project Overview

This project simulates a 4-cell battery pack and monitors important battery parameters through a real-time-style dashboard.

The system demonstrates battery modelling, State of Charge estimation, cell monitoring and fault detection.

## Features

- 4S Lithium-ion battery simulation
- State of Charge (SOC) estimation
- Individual cell voltage monitoring
- Cell temperature monitoring
- Cell imbalance detection
- Overvoltage and undervoltage detection
- Overcurrent detection
- Overtemperature detection
- Fault injection and scenario testing
- Interactive Streamlit dashboard
- Battery health analysis and cell comparison

## Technologies Used

- C++
- Python
- Streamlit
- Pandas
- Plotly
- Git and GitHub

## Project Architecture

C++ Battery Simulation
        |
        v
   CSV Data Logging
        |
        v
 Python Streamlit Dashboard
        |
        v
 Battery Monitoring and Analysis

## How to Run

### 1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

### 2. Install dependencies

pip install -r requirements.txt

### 3. Compile the C++ firmware simulator

g++ -std=c++17 firmware/main.cpp -o bms.exe

### 4. Run the simulation

.\bms.exe

### 5. Launch the dashboard

python -m streamlit run dashboard/app.py

## Fault Detection Scenarios

- Undervoltage
- Overvoltage
- Overcurrent
- Overtemperature
- Cell imbalance

## Project Status

Software simulation completed with fault injection and dashboard-based analysis.

## Disclaimer

This is an educational software simulation. It is not a
validated or safety-certified battery protection system.
