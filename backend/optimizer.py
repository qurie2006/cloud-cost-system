from dashboard import show_dashboard
from monitor import get_cpu_usage
from auto_optimizer import stop_instance
import numpy as np
import pandas as pd
import os

# 1. Classical ML anomaly model (dummy for now)
class ClassicalAnomalyModel:
    def __init__(self):
        # In practice: scikit-learn, XGBoost, or custom rules
        pass

    def predict_proba(self, X):
        # X: 1D or 2D features (e.g., [cost, cpu, mem, net_io])
        # here: linear proxy
        X = np.atleast_2d(X)[0]
        score = np.clip(0.3 + 0.4 * (X[0] ** 2 - 0.5), 0.0, 1.0)
        return np.array([[1 - score, score]])  # binary prob: [normal, anomaly]

# 2. QML anomaly model (classical proxy for now, later VQC / Q‑kernel)
class QMLAnomalyModel:
    def __init__(self):
        # In practice: PennyLane VQC, Q‑kernel, or variational circuit
        pass

    def predict(self, X):
        # X: [cost, cpu, mem, net_io]
        X = np.array(X)
        # Simple proxy: oscillating function on Z‑scores
        z_scores = (X - 0.5) * 4
        logits = np.sin(np.sum(z_scores**2)) * 2.0
        return 1 / (1 + np.exp(-logits))  # in [0, 1]

# 3. Helper: alpha schedule (shift from ML‑heavy to QML‑heavy)
def alpha_schedule(epoch, total_epochs):
    # 0.9 at start → 0.5 at end
    return 0.5 + 0.4 * np.exp(-epoch / (total_epochs / 4))

def combined_anomaly_score(metrics, model_ml, model_qml, epoch, total_epochs):
    # metrics: list [cost, cpu, mem, net_io]
    anomaly_ml = model_ml.predict_proba([metrics])[0][1]
    anomaly_qml = model_qml.predict(metrics)
    alpha = alpha_schedule(epoch, total_epochs)
    return alpha * anomaly_ml + (1 - alpha) * anomaly_qml


# 4. HybridOptimizer: GWO + Darwinian PSO using your cost formula
class HybridOptimizer:
    def __init__(self, n_particles=50, n_dims=4):
        self.n_particles = n_particles
        self.n_dims = n_dims
        self.bounds = np.array([
            (1, 10),      # n_servers
            (0.01, 0.1),  # cost_per_server
            (1, 24),      # time_hrs
            (0.5, 2.0),   # usage_factor
        ])
        self.lb, self.ub = self.bounds[:,0], self.bounds[:,1]
        self.w1, self.w2, self.w3 = 0.6, 0.3, 0.1

    def compute_fitness(self, params, anomaly_total):
        n_servers, cost_per_server, time_hrs, usage_factor = params
        MaxCost = 1.0

        Cost = n_servers * cost_per_server * time_hrs
        CurrentUsage = 50 * usage_factor
        MaxUsage = 100
        UsageScore = CurrentUsage / MaxUsage

        # Use anomaly_total from ML+QML here
        noise = np.random.uniform(0, 0.02)
        Fitness = (
            self.w1 * (Cost / MaxCost) +
            self.w2 * UsageScore +
            self.w3 * anomaly_total+
            noise
        )
        return Fitness

    def gwo_update(self, alpha_pos, beta_pos, delta_pos, positions):
        a = 2 - 10 * (1/20)
        for i in range(len(positions)):
            total = np.zeros(self.n_dims)
            for leader in [alpha_pos, beta_pos, delta_pos]:
                r1, r2 = np.random.rand(2)
                A = 2 * a * r1 - a
                C = 2 * r2
                D = abs(C * leader - positions[i])
                total += leader - A * D
            positions[i] = np.clip(total / 3, self.lb, self.ub)
        return positions

    def darwinian_pso(self, elite_solutions, anomaly_total, n_gens=15):
        swarm = np.array(elite_solutions)  # (5, 4)
        n_swarm = len(swarm)
        w, c1, c2 = 0.729, 1.494, 1.494

        pbest = swarm.copy()
        pbest_fit = np.array([self.compute_fitness(p, anomaly_total) for p in pbest])
        gbest = pbest[np.argmin(pbest_fit)]
        velocities = np.random.uniform(-0.1, 0.1, swarm.shape)

        for gen in range(n_gens):
            r1, r2 = np.random.rand(2, *swarm.shape)
            velocities = (
                w * velocities +
                c1 * r1 * (pbest - swarm) +
                c2 * r2 * (gbest - swarm)
            )
            swarm += velocities
            swarm = np.clip(swarm, self.lb, self.ub)

            fits = np.array([self.compute_fitness(s, anomaly_total) for s in swarm])
            elite_idx = np.argsort(fits)[:n_swarm // 2]
            # Darwinian mutation
            swarm[elite_idx] += np.random.normal(0, 0.02, swarm[elite_idx].shape)
            swarm = np.clip(swarm, self.lb, self.ub)

            better = fits < pbest_fit
            pbest[better] = swarm[better]
            pbest_fit[better] = fits[better]
            gbest = pbest[np.argmin(pbest_fit)]

        best_idx = np.argmin(pbest_fit)
        params = pbest[best_idx]
        fitness = pbest_fit[best_idx]
        return params, fitness

    def optimize_once(self, metrics, anomaly_total):
        positions = np.random.uniform(self.lb, self.ub, (self.n_particles, self.n_dims))

        # GWO phase
        for _ in range(20):
            fitnesses = np.array([self.compute_fitness(p, anomaly_total) for p in positions])
            sorted_idx = np.argsort(fitnesses)
            alpha, beta, delta = positions[sorted_idx[:3]]
            positions = self.gwo_update(alpha, beta, delta, positions.copy())

        # Top 5 elites
        final_fits = np.array([self.compute_fitness(p, anomaly_total) for p in positions])
        top5_idx = np.argsort(final_fits)[:5]
        top5 = positions[top5_idx]
        top5_fits = final_fits[top5_idx]

        # Darwinian PSO on top 5
        best_params, best_fitness = self.darwinian_pso(top5, anomaly_total)

        # Extra breakdown (Cost, UsageScore, AnomalyScore)
        n_servers, cost_per_server, time_hrs, usage_factor = best_params
        Cost = n_servers * cost_per_server * time_hrs
        CurrentUsage = 50 * usage_factor
        MaxUsage = 100
        UsageScore = CurrentUsage / MaxUsage
        AnomalyScore = anomaly_total  # using the blended ML+QML score

        return {
            "top5_gwo": {
                "fitnesses": top5_fits.tolist(),
                "params": top5.tolist(),
            },
            "pso_best": {
                "params": best_params.tolist(),
                "fitness": best_fitness,
                "n_servers": n_servers,
                "cost_per_server": cost_per_server,
                "time_hrs": time_hrs,
                "usage_factor": usage_factor,
                "Cost": Cost,
                "UsageScore": UsageScore,
                "AnomalyScore": AnomalyScore,
            },
            "improvement_pct": (min(top5_fits) - best_fitness) / min(top5_fits) * 100,
        }


# 5. Emulated live metrics (replace with AWS/GCP APIs later)
def get_live_metrics():

    cpu = get_cpu_usage()

    # normalize values for model input
    cost = cpu / 100
    mem = 0.5        # placeholder (free tier limitation)
    net_io = 1.0     # placeholder

    return [cost, cpu, mem, net_io]


# 6. Main loop: Epochs + ML/QML + GWO → PSO
def main_loop(total_epochs=100):
    # Instantiate models
    model_ml = ClassicalAnomalyModel()
    model_qml = QMLAnomalyModel()

    # Create folder for logs
    os.makedirs("output", exist_ok=True)

    history = []

    for epoch in range(total_epochs):

        metrics = get_live_metrics()

        anomaly_total = combined_anomaly_score(
            metrics, model_ml, model_qml, epoch, total_epochs
        )
        if epoch == 5:
            print("Simulated cloud cost spike!")
            anomaly_total = 0.9

        # 2. Compute hybrid anomaly score (ML + QML)
        anomaly_total = combined_anomaly_score(metrics, model_ml, model_qml, epoch, total_epochs)

        # 3. Only optimize if anomaly is significant
        if anomaly_total > 0.1:
            print("High anomaly detected → executing optimization")
            print(f"\nEpoch {epoch}: anomaly = {anomaly_total:.4f}, running GWO → PSO...")
            stop_instance()

            # 4. Run hybrid optimizer with anomaly_total
            opt = HybridOptimizer()
            result = opt.optimize_once(metrics, anomaly_total)

            # 5. Log best PSO solution
            p = result["pso_best"]

            log_entry = {
                "epoch": epoch,
                "anomaly_total": anomaly_total,
                "Cost": p["Cost"],
                "UsageScore": p["UsageScore"],
                "AnomalyScore": p["AnomalyScore"],
                "fitness": p["fitness"],
                "n_servers": p["n_servers"],
                "cost_per_server": p["cost_per_server"],
                "time_hrs": p["time_hrs"],
                "usage_factor": p["usage_factor"],
                "improvement_pct": result["improvement_pct"],
            }

            history.append(log_entry)

            print(f"   n_servers = {p['n_servers']:.2f}")
            print(f"   Cost      = {p['Cost']:.4f}")
            print(f"   Fitness   = {p['fitness']:.4f}")
            print(f"   Improve % = {result['improvement_pct']:.1f}%")

        else:
            print(f"Epoch {epoch}: anomaly too low = {anomaly_total:.4f}, no optimization.")

    # 7. Save history
    # 7. Save history safely
    if history:
        df = pd.DataFrame(history)
        df.to_csv("output/optimization_history.csv", index=False)

        print("\nSaved optimization history to: output/optimization_history.csv")
        print(f"Runs with optimization: {len(history)} epochs out of {total_epochs}")
    else:
        print("\nNo optimizations occurred — CSV not created.")

    show_dashboard()


# Run the loop
if __name__ == "__main__":
    main_loop(total_epochs=50)