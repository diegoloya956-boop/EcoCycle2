import numpy as np
from ecocycle.physics import wheel_power_total, drivetrain_energy_wh

def test_energy_positive():
    v = np.array([0, 5, 10, 5, 0], dtype=float)
    dt = 1.0
    pw = wheel_power_total(100.0, 0.3, 0.006, v, 0.0, dt)
    net_wh, tr_wh, reg_wh = drivetrain_energy_wh(pw, dt)
    assert tr_wh >= 0 and reg_wh >= 0 and net_wh > 0
