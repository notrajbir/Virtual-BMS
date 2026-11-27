
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Virtual BMS Dashboard",
    page_icon="🔋",
    layout="wide"
)

st.title("🔋 Virtual Battery Management System")
st.caption("4S Lithium-Ion Battery Simulation | C++ Firmware + Python Dashboard")

# Locate CSV relative to this Python file
CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "bms_log.csv"


@st.cache_data
def load_data(file_path, modified_time):
    return pd.read_csv(file_path)

if not CSV_PATH.exists():
    st.error(f"CSV file not found: {CSV_PATH}")
    st.info("Run your C++ firmware first to generate bms_log.csv.")
    st.stop()

try:
    df = load_data(str(CSV_PATH), CSV_PATH.stat().st_mtime)
except Exception as error:
    st.error(f"Could not read the CSV file: {error}")
    st.stop()


# Configured cell capacities from the C++ battery model
NOMINAL_CAPACITY_AH = 2.50

CELL_CAPACITIES_AH = [
    2.50,
    2.45,
    2.55,
    2.40
]

# Simplified capacity-based SOH estimate
average_capacity = sum(CELL_CAPACITIES_AH) / len(CELL_CAPACITIES_AH)

battery_soh = (
    average_capacity / NOMINAL_CAPACITY_AH
) * 100

# Latest simulation readings
latest = df.iloc[-1]

cell_voltages = [
    latest["cell1_v"],
    latest["cell2_v"],
    latest["cell3_v"],
    latest["cell4_v"]
]

cell_temperatures = [
    latest["temp1"],
    latest["temp2"],
    latest["temp3"],
    latest["temp4"]
]

voltage_spread = max(cell_voltages) - min(cell_voltages)
average_temperature = sum(cell_temperatures) / 4


st.subheader("Advanced Battery Health Analysis")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Estimated SOH",
    f"{battery_soh:.1f}%"
)

col2.metric(
    "Cell Voltage Spread",
    f"{voltage_spread * 1000:.1f} mV"
)

col3.metric(
    "Average Temperature",
    f"{average_temperature:.1f} °C"
)

if df.empty:
    st.warning("The CSV file is empty. Run the firmware again.")
    st.stop()

required_columns = [
    "time", "current", "pack_voltage", "soc",
    "cell1_v", "cell2_v", "cell3_v", "cell4_v",
    "temp1", "temp2", "temp3", "temp4",
    "imbalance", "fault"
]

missing = [column for column in required_columns if column not in df.columns]

if missing:
    st.error(f"Missing CSV columns: {', '.join(missing)}")
    st.stop()

# Convert numerical columns safely
numeric_columns = [column for column in required_columns if column != "fault"]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=["time", "current", "pack_voltage", "soc"])

if df.empty:
    st.error("No valid numerical records found in the CSV.")
    st.stop()

latest = df.iloc[-1]


fault_text = df["fault"].fillna("").astype(str).str.strip()

normal_values = ["", "0", "none", "no fault", "ok", "normal"]

fault_mask = ~fault_text.str.lower().isin(normal_values)
fault_rows = df[fault_mask]

if fault_mask.iloc[-1]:
    st.error(f"⚠️ BMS Fault: {latest['fault']}")
else:
    st.success("✅ No active BMS fault in the latest record")

st.subheader("Battery Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Pack Voltage",
    f"{latest['pack_voltage']:.2f} V"
)

col2.metric(
    "State of Charge",
    f"{latest['soc']:.1f}%"
)

col3.metric(
    "Current",
    f"{latest['current']:.2f} A",
    help="Positive = discharging; negative = charging"
)

temperature_columns = ["temp1", "temp2", "temp3", "temp4"]
latest_temperature = latest[temperature_columns].max()

col4.metric(
    "Maximum Temperature",
    f"{latest_temperature:.1f} °C"
)

st.divider()

st.subheader("Individual Cell Voltages")

cell_columns = ["cell1_v", "cell2_v", "cell3_v", "cell4_v"]

cell_cols = st.columns(4)

for index, column in enumerate(cell_columns):
    cell_cols[index].metric(
        f"Cell {index + 1}",
        f"{latest[column]:.3f} V"
    )

fig_cells = px.line(
    df,
    x="time",
    y=cell_columns,
    title="Cell Voltage vs Time",
    labels={
        "time": "Time (seconds)",
        "value": "Voltage (V)",
        "variable": "Cell"
    }
)

st.plotly_chart(fig_cells, use_container_width=True)


st.subheader("Battery Performance")

left, right = st.columns(2)

with left:
    fig_soc = px.line(
        df,
        x="time",
        y="soc",
        title="State of Charge vs Time",
        labels={
            "time": "Time (seconds)",
            "soc": "SOC (%)"
        }
    )
    st.plotly_chart(fig_soc, use_container_width=True)

with right:
    fig_voltage = px.line(
        df,
        x="time",
        y="pack_voltage",
        title="Pack Voltage vs Time",
        labels={
            "time": "Time (seconds)",
            "pack_voltage": "Voltage (V)"
        }
    )
    st.plotly_chart(fig_voltage, use_container_width=True)



left, right = st.columns(2)

with left:
    fig_current = px.line(
        df,
        x="time",
        y="current",
        title="Charge / Discharge Current",
        labels={
            "time": "Time (seconds)",
            "current": "Current (A)"
        }
    )
    st.plotly_chart(fig_current, use_container_width=True)

with right:
    fig_temp = px.line(
        df,
        x="time",
        y=temperature_columns,
        title="Cell Temperature vs Time",
        labels={
            "time": "Time (seconds)",
            "value": "Temperature (°C)",
            "variable": "Cell"
        }
    )
    st.plotly_chart(fig_temp, use_container_width=True)



st.subheader("Cell Imbalance")

fig_imbalance = px.line(
    df,
    x="time",
    y="imbalance",
    title="Maximum Cell Voltage Difference",
    labels={
        "time": "Time (seconds)",
        "imbalance": "Voltage Difference (V)"
    }
)

st.plotly_chart(fig_imbalance, use_container_width=True)



st.subheader("BMS Fault Log")

if fault_rows.empty:
    st.info("No faults were recorded during this simulation.")
else:
    st.dataframe(
        fault_rows[["time", "pack_voltage", "current", "soc", "scenario", "fault"]],
        use_container_width=True
    )



with st.expander("View Raw Simulation Data"):
    st.dataframe(df, use_container_width=True)

st.download_button(
    label="Download Simulation CSV",
    data=df.to_csv(index=False),
    file_name="bms_log.csv",
    mime="text/csv"
)

st.caption(
    "Educational software simulation only. "
    "Voltage and temperature behaviour use simplified battery models."
)


# Individual Cell Comparison

st.subheader("Individual Cell Analysis")

cell_names = ["Cell 1", "Cell 2", "Cell 3", "Cell 4"]

cell_data = pd.DataFrame({
    "Cell": cell_names,
    "Voltage (V)": cell_voltages,
    "Temperature (°C)": cell_temperatures,
    "Capacity (Ah)": CELL_CAPACITIES_AH
})

# Display three comparison charts
col1, col2 = st.columns(2)

with col1:
    st.write("### Cell Voltage Comparison")
    st.bar_chart(
        cell_data.set_index("Cell")[["Voltage (V)"]]
    )

with col2:
    st.write("### Cell Temperature Comparison")
    st.bar_chart(
        cell_data.set_index("Cell")[["Temperature (°C)"]]
    )

st.write("### Cell Capacity Comparison")
st.bar_chart(
    cell_data.set_index("Cell")[["Capacity (Ah)"]]
)

# Detailed cell readings
st.write("### Cell Details")
st.dataframe(cell_data, use_container_width=True)


# Fault Analytics

st.subheader("BMS Fault Analytics")

# Convert semicolon-separated fault codes into individual records
fault_events = df.assign(
    fault_type=df["fault"].fillna("").str.split(";")
).explode("fault_type")

fault_events["fault_type"] = fault_events["fault_type"].str.strip()

# Remove normal and empty entries
fault_events = fault_events[
    (fault_events["fault_type"] != "") &
    (fault_events["fault_type"] != "NORMAL")
]

# Total fault occurrences and affected simulation records
total_faults = len(fault_events)
affected_records = fault_events["time"].nunique()

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Fault Occurrences", total_faults)

with col2:
    st.metric("Records With Faults", affected_records)

# Count each fault type
fault_counts = (
    fault_events["fault_type"]
    .value_counts()
    .rename_axis("Fault Type")
    .reset_index(name="Occurrences")
)

st.write("### Fault Type Distribution")

if not fault_counts.empty:
    st.bar_chart(
        fault_counts.set_index("Fault Type")[["Occurrences"]]
    )
    st.dataframe(fault_counts, use_container_width=True)
else:
    st.info("No faults detected in this simulation.")

# Scenario-wise analysis
if "scenario" in df.columns:
    st.write("### Scenario-wise Fault Analysis")

    scenario_data = df.copy()

    scenario_data["has_fault"] = (
        scenario_data["fault"].fillna("")
        .apply(
            lambda x: any(
                item.strip() not in ("", "NORMAL")
                for item in x.split(";")
            )
        )
    )

    scenario_summary = (
        scenario_data.groupby("scenario")["has_fault"]
        .sum()
        .reset_index(name="Fault Records")
    )

    st.bar_chart(
        scenario_summary.set_index("scenario")[["Fault Records"]]
    )

    st.dataframe(scenario_summary, use_container_width=True)
