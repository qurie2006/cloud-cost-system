from flask import Flask, jsonify
from flask_cors import CORS
from qml_model import qml_detect
from monitor import get_cpu_history
import pandas as pd
import os
import random


app = Flask(__name__)
CORS(app)

FILE = "output/optimization_history.csv"

@app.route("/api/dashboard")
def dashboard():
    try:
        cpu_list = get_cpu_history()

        if not cpu_list:
            return jsonify({"summary": {}, "history": []})

        history = []

        for i, cpu in enumerate(cpu_list):
            cost = round(0.2 + cpu * 0.5 + random.uniform(0, 0.1), 2)
            anomaly = qml_detect(cpu, cost)

            history.append({
                "epoch": i,
                "Cost": cost,
                "anomaly_total": anomaly,
                "fitness": 0.9 if cpu > 20 else 0.5,
                "cpu_usage": cpu
            })

        costs = [x["Cost"] for x in history]

        summary = {
            "total_runs": len(history),
            "avg_cost": sum(costs)/len(costs),
            "avg_fitness": sum(x["fitness"] for x in history)/len(history),
            "max_anomaly": max(x["anomaly_total"] for x in history),
            "cpu_usage": cpu_list[-1]  # latest CPU
        }

        return jsonify({
            "summary": summary,
            "history": history
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))