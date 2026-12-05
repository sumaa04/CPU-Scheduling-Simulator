
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from algorithms import (
    fcfs,
    sjf,
    priority_non_preemptive,
    srtf,
    round_robin,
    priority_preemptive
)

from utils import calculate_averages


# ==========================================
# PAGE SETTINGS AND DESIGN
# ==========================================

st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="⚙️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

h1, h2, h3 {
    color: #142d4e;
}

.stButton > button {
    background-color: #1e5aa8;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 25px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #153f78;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #e8eff8;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# GANTT CHART FUNCTION
# ==========================================

def draw_gantt_chart(chart):

    fig, ax = plt.subplots(figsize=(11, 2.5))

    colors = plt.cm.Set3.colors

    for i, segment in enumerate(chart):

        pid = segment["PID"]
        start = segment["Start"]
        end = segment["End"]

        duration = end - start

        color = "#b8c2cc" if pid == "Idle" else colors[i % len(colors)]

        ax.barh(
            0,
            duration,
            left=start,
            height=0.5,
            color=color,
            edgecolor="#26364a"
        )

        ax.text(
            start + duration / 2,
            0,
            pid,
            ha="center",
            va="center",
            fontsize=10,
            fontweight="bold"
        )

    # Show time values on the X-axis
    times = sorted(set(
        [s["Start"] for s in chart] +
        [s["End"] for s in chart]
    ))

    ax.set_xticks(times)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title("CPU Execution Timeline")

    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ CPU Scheduler")

algorithm = st.sidebar.selectbox(
    "Select Scheduling Algorithm",
    [
        "FCFS",
        "SJF",
        "Priority Non-Preemptive",
        "SRTF",
        "Round Robin",
        "Priority Preemptive"
    ]
)

time_quantum = 2

if algorithm == "Round Robin":

    time_quantum = st.sidebar.number_input(
        "Time Quantum",
        min_value=1,
        value=2,
        step=1
    )


# ==========================================
# MAIN DASHBOARD
# ==========================================

st.title("CPU Scheduling Algorithm Simulator")

st.write(
    "An interactive tool to understand and compare "
    "CPU scheduling algorithms."
)

st.divider()

st.subheader("01. Process Input")

st.write(
    "Enter the process details below. "
    "You can add or remove processes using the table."
)


# ==========================================
# PROCESS INPUT TABLE
# ==========================================

priority_needed = algorithm in [
    "Priority Non-Preemptive",
    "Priority Preemptive"
]

# Default process details
if priority_needed:

    default_data = {
        "PID": ["P1", "P2", "P3"],
        "AT": [0, 1, 2],
        "BT": [5, 3, 2],
        "Priority": [2, 1, 3]
    }

else:

    default_data = {
        "PID": ["P1", "P2", "P3"],
        "AT": [0, 1, 2],
        "BT": [5, 3, 2]
    }


# Display editable table
process_data = st.data_editor(
    pd.DataFrame(default_data),
    num_rows="dynamic",
    use_container_width=True,
    key="process_table",
    column_config={
        "PID": st.column_config.TextColumn(
            "Process ID",
            required=True
        ),
        "AT": st.column_config.NumberColumn(
            "Arrival Time",
            min_value=0,
            step=1,
            required=True
        ),
        "BT": st.column_config.NumberColumn(
            "Burst Time",
            min_value=1,
            step=1,
            required=True
        ),
        "Priority": st.column_config.NumberColumn(
            "Priority",
            min_value=1,
            step=1,
            required=True
        )
    }
)


# ==========================================
# RUN SIMULATION
# ==========================================

if st.button("▶ Run Simulation", use_container_width=True):

    processes = []
    error = None

    # Convert table rows into process dictionaries
    for _, row in process_data.iterrows():

        pid = str(row["PID"]).strip()

        if not pid or pid.lower() == "nan":
            error = "Every process must have a Process ID."
            break

        if pd.isna(row["AT"]) or pd.isna(row["BT"]):
            error = "Arrival Time and Burst Time cannot be empty."
            break

        at = row["AT"]
        bt = row["BT"]

        if not float(at).is_integer() or not float(bt).is_integer():
            error = "Arrival Time and Burst Time must be whole numbers."
            break

        at = int(at)
        bt = int(bt)

        if at < 0 or bt <= 0:
            error = "Arrival Time must be 0 or more and Burst Time must be positive."
            break

        process = {
            "PID": pid,
            "AT": at,
            "BT": bt
        }

        if priority_needed:

            if pd.isna(row["Priority"]):
                error = "Enter a priority for every process."
                break

            priority = row["Priority"]

            if not float(priority).is_integer() or priority < 1:
                error = "Priority must be a positive whole number."
                break

            process["Priority"] = int(priority)

        processes.append(process)

    # Check for duplicate process IDs
    pids = [p["PID"] for p in processes]

    if not error and len(pids) != len(set(pids)):
        error = "Process IDs must be unique."

    if not processes and not error:
        error = "Please enter at least one process."

    # Show validation error
    if error:

        st.error(error)

    else:

        # Select and execute the algorithm
        if algorithm == "FCFS":
            results, chart = fcfs(processes)

        elif algorithm == "SJF":
            results, chart = sjf(processes)

        elif algorithm == "Priority Non-Preemptive":
            results, chart = priority_non_preemptive(processes)

        elif algorithm == "SRTF":
            results, chart = srtf(processes)

        elif algorithm == "Round Robin":
            results, chart = round_robin(processes, time_quantum)

        else:
            results, chart = priority_preemptive(processes)


        # ==================================
        # DISPLAY RESULTS
        # ==================================

        st.divider()
        st.subheader("02. Simulation Results")

        st.write("Selected Algorithm:", algorithm)

        # Gantt Chart
        st.markdown("### Gantt Chart")
        draw_gantt_chart(chart)

        # Calculate average values
        avg_tat, avg_wt = calculate_averages(results)

        col1, col2 = st.columns(2)

        col1.metric(
            "Average Turnaround Time",
            f"{avg_tat:.2f}"
        )

        col2.metric(
            "Average Waiting Time",
            f"{avg_wt:.2f}"
        )

        # Results table
        st.markdown("### Process Details")

        result_df = pd.DataFrame(results)

        st.dataframe(
            result_df,
            use_container_width=True,
            hide_index=True
        )

        st.success("Simulation completed successfully!")


# ==========================================
# FORMULAS AND FOOTER
# ==========================================

with st.expander("View Scheduling Formulas"):

    st.write("Completion Time (CT) = Time at which a process finishes")

    st.write("Turnaround Time (TAT) = CT − AT")

    st.write("Waiting Time (WT) = TAT − BT")

st.divider()

st.caption("CPU Scheduling Algorithm Simulator | Operating Systems Project")
