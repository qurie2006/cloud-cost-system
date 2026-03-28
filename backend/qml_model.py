def qml_detect(cpu, cost):
    """
    Simulated QML anomaly detection
    (acts like a quantum model for hackathon)
    """

    # simple logic for now
    if cpu < 10 and cost > 5:
        return 1   # anomaly
    elif cpu < 5:
        return 1
    else:
        return 0