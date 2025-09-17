import numpy as np

def simple_urban(duration_s: int = 600, dt: float = 1.0):
    t = np.arange(0, duration_s, dt)
    v = np.zeros_like(t, dtype=float)
    for i, time in enumerate(t):
        if time < 60:        v[i] = time/6.0
        elif time < 120:     v[i] = 10.0
        elif time < 150:     v[i] = max(0.0, 10.0 - (time-120)/3.0)
        elif time < 210:     v[i] = (time-150)/6.0
        elif time < 300:     v[i] = 10.0
        elif time < 330:     v[i] = max(0.0, 10.0 - (time-300)/2.0)
        else:                v[i] = 5.0
    return v, dt
