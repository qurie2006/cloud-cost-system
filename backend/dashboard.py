import pandas as pd
import matplotlib.pyplot as plt
import os

def show_dashboard():
    file = "output/optimization_history.csv"

    if not os.path.exists(file) or os.path.getsize(file) == 0:
        print("No optimization data available yet.")
        return

    try:
        df = pd.read_csv(file)
    except pd.errors.EmptyDataError:
        print("CSV exists but contains no usable data.")
        return

    print("\n========== CLOUD COST DASHBOARD ==========")
    print("Total Optimizations:", len(df))
    print("Average Fitness:", df["fitness"].mean())
    print("Average Cost:", df["Cost"].mean())
    print("Max Anomaly:", df["anomaly_total"].max())

    # ----- Visualization -----

    import pandas as pd
import matplotlib.pyplot as plt
import os

def show_dashboard():
    file = "output/optimization_history.csv"

    if not os.path.exists(file) or os.path.getsize(file) == 0:
        print("No optimization data available yet.")
        return

    df = pd.read_csv(file)

    print("\n========== CLOUD COST DASHBOARD ==========")
    print("Total Optimizations:", len(df))
    print("Average Fitness:", df["fitness"].mean())
    print("Average Cost:", df["Cost"].mean())
    print("Max Anomaly:", df["anomaly_total"].max())

    # ----- Visualization -----

    plt.figure()

    plt.plot(df["epoch"], df["Cost"])
    plt.xlabel("Epoch")
    plt.ylabel("Cost")
    plt.title("Cloud Cost Over Time")

    plt.savefig("output/cost_trend.png")

    print("\nGraph saved: output/cost_trend.png")