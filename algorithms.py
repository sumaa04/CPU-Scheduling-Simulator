
# ==========================================
# COMMON FUNCTIONS
# ==========================================

def add_segment(chart, pid, start, end, merge=False):
    """Add a process to the Gantt chart."""

    if merge and chart and chart[-1]["PID"] == pid:
        chart[-1]["End"] = end
    else:
        chart.append({
            "PID": pid,
            "Start": start,
            "End": end
        })


def save_result(results, process, ct, priority=False):
    """Calculate and save process results."""

    at = process["AT"]
    bt = process["BT"]

    result = {
        "PID": process["PID"],
        "AT": at,
        "BT": bt,
        "CT": ct,
        "TAT": ct - at,
        "WT": ct - at - bt
    }

    if priority:
        result["Priority"] = process["Priority"]

    results.append(result)


# ==========================================
# 1. FIRST COME FIRST SERVED (FCFS)
# ==========================================

def fcfs(processes):

    processes = sorted(processes, key=lambda p: p["AT"])

    time = 0
    results = []
    chart = []

    for p in processes:

        if time < p["AT"]:
            add_segment(chart, "Idle", time, p["AT"])
            time = p["AT"]

        start = time
        time += p["BT"]

        add_segment(chart, p["PID"], start, time)
        save_result(results, p, time)

    return results, chart


# ==========================================
# 2. SHORTEST JOB FIRST (SJF)
# ==========================================

def sjf(processes):

    remaining = processes.copy()
    time = 0
    results = []
    chart = []

    while remaining:

        available = [
            p for p in remaining
            if p["AT"] <= time
        ]

        if not available:

            next_time = min(p["AT"] for p in remaining)
            add_segment(chart, "Idle", time, next_time)
            time = next_time
            continue

        p = min(available, key=lambda p: (p["BT"], p["AT"]))

        start = time
        time += p["BT"]

        add_segment(chart, p["PID"], start, time)
        save_result(results, p, time)

        remaining.remove(p)

    return results, chart


# ==========================================
# 3. PRIORITY NON-PREEMPTIVE
# ==========================================

def priority_non_preemptive(processes):

    remaining = processes.copy()
    time = 0
    results = []
    chart = []

    while remaining:

        available = [
            p for p in remaining
            if p["AT"] <= time
        ]

        if not available:

            next_time = min(p["AT"] for p in remaining)
            add_segment(chart, "Idle", time, next_time)
            time = next_time
            continue

        p = min(
            available,
            key=lambda p: (p["Priority"], p["AT"])
        )

        start = time
        time += p["BT"]

        add_segment(chart, p["PID"], start, time)
        save_result(results, p, time, priority=True)

        remaining.remove(p)

    return results, chart


# ==========================================
# 4. SHORTEST REMAINING TIME FIRST (SRTF)
# ==========================================

def srtf(processes):

    remaining = {
        p["PID"]: p["BT"] for p in processes
    }

    time = 0
    completed = 0
    results = []
    chart = []

    while completed < len(processes):

        available = [
            p for p in processes
            if p["AT"] <= time
            and remaining[p["PID"]] > 0
        ]

        if not available:

            next_time = min(
                p["AT"] for p in processes
                if remaining[p["PID"]] > 0
            )

            add_segment(chart, "Idle", time, next_time)
            time = next_time
            continue

        p = min(
            available,
            key=lambda p: (remaining[p["PID"]], p["AT"])
        )

        pid = p["PID"]

        add_segment(chart, pid, time, time + 1, merge=True)

        time += 1
        remaining[pid] -= 1

        if remaining[pid] == 0:
            save_result(results, p, time)
            completed += 1

    return results, chart


# ==========================================
# 5. ROUND ROBIN
# ==========================================

from collections import deque


def round_robin(processes, time_quantum):

    remaining = {
        p["PID"]: p["BT"] for p in processes
    }

    processes = sorted(processes, key=lambda p: p["AT"])

    queue = deque()
    time = 0
    index = 0
    completed = 0

    results = []
    chart = []

    while completed < len(processes):

        # Add arrived processes to the queue
        while (
            index < len(processes)
            and processes[index]["AT"] <= time
        ):
            queue.append(processes[index])
            index += 1

        # CPU idle when queue is empty
        if not queue:

            next_time = processes[index]["AT"]
            add_segment(chart, "Idle", time, next_time)
            time = next_time
            continue

        p = queue.popleft()
        pid = p["PID"]

        start = time
        run_time = min(time_quantum, remaining[pid])

        time += run_time
        remaining[pid] -= run_time

        add_segment(chart, pid, start, time)

        # Add newly arrived processes
        while (
            index < len(processes)
            and processes[index]["AT"] <= time
        ):
            queue.append(processes[index])
            index += 1

        if remaining[pid] == 0:

            save_result(results, p, time)
            completed += 1

        else:
            queue.append(p)

    return results, chart


# ==========================================
# 6. PRIORITY PREEMPTIVE
# ==========================================

def priority_preemptive(processes):

    remaining = {
        p["PID"]: p["BT"] for p in processes
    }

    time = 0
    completed = 0
    results = []
    chart = []

    while completed < len(processes):

        available = [
            p for p in processes
            if p["AT"] <= time
            and remaining[p["PID"]] > 0
        ]

        if not available:

            next_time = min(
                p["AT"] for p in processes
                if remaining[p["PID"]] > 0
            )

            add_segment(chart, "Idle", time, next_time)
            time = next_time
            continue

        p = min(
            available,
            key=lambda p: (p["Priority"], p["AT"])
        )

        pid = p["PID"]

        add_segment(chart, pid, time, time + 1, merge=True)

        time += 1
        remaining[pid] -= 1

        if remaining[pid] == 0:

            save_result(results, p, time, priority=True)
            completed += 1

    return results, chart
