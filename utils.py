
def calculate_averages(results):

    if not results:
        return 0, 0

    total_tat = 0
    total_wt = 0

    for process in results:
        total_tat += process["TAT"]
        total_wt += process["WT"]

    count = len(results)

    average_tat = total_tat / count
    average_wt = total_wt / count

    return average_tat, average_wt
