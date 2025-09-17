from __future__ import annotations
import numpy as np
G = 9.80665
AIR_DENS = 1.225

def rolling_force(mass_kg: float, c_rr: float) -> float:
    return mass_kg * G * c_rr

def aero_force(CdA_m2: float, v_mps: np.ndarray) -> np.ndarray:
    return 0.5 * AIR_DENS * CdA_m2 * v_mps**2

def grade_force(mass_kg: float, grade_frac: float) -> float:
    return mass_kg * G * grade_frac

def accel_force(mass_kg: float, v_mps: np.ndarray, dt: float) -> np.ndarray:
    a = np.diff(v_mps, prepend=v_mps[0]) / dt
    return mass_kg * a

def wheel_power_total(mass_kg: float, CdA_m2: float, c_rr: float,
                      v_mps: np.ndarray, grade_frac: float, dt: float) -> np.ndarray:
    Fr = rolling_force(mass_kg, c_rr)
    Fa = aero_force(CdA_m2, v_mps)
    Fg = grade_force(mass_kg, grade_frac)
    Fa_x = accel_force(mass_kg, v_mps, dt)
    F_total = Fr + Fa + Fg + Fa_x
    return F_total * v_mps  # W

def drivetrain_energy_wh(power_w: np.ndarray, dt: float,
                         eta_drive: float = 0.9,
                         eta_regen: float = 0.6,
                         max_regen_kw: float = 5.0) -> tuple[float, float, float]:
    traction_w = np.clip(power_w, 0, None)
    brake_w = -np.clip(power_w, None, 0)
    traction_wh = traction_w.sum() * dt / 3600.0
    upstream_wh = traction_wh / max(eta_drive, 1e-6)
    regen_cap_w = max_regen_kw * 1000.0
    regen_w = np.minimum(brake_w, regen_cap_w)
    regen_wh_recov = (regen_w.sum() * dt / 3600.0) * eta_regen
    net_wh = upstream_wh - regen_wh_recov
    return float(net_wh), float(traction_wh), float(regen_wh_recov)

def fuel_from_energy_wh(net_wh: float,
                        kind: str = "ev",
                        eta_tank_to_wheel: float = 0.25,
                        lhv_MJ_per_kg: float = 43.0,
                        density_g_per_ml: float = 0.745) -> dict:
    if kind.lower() == "ev":
        return {"kind": "ev", "grid_kWh": net_wh/1000.0}
    tank_wh = net_wh / max(eta_tank_to_wheel, 1e-6)
    tank_j = tank_wh * 3600.0
    kg = tank_j / (lhv_MJ_per_kg * 1e6)
    L = kg / (density_g_per_ml/1000.0)
    gal = L / 3.78541
    co2_kg = 2.31 * L
    return {"kind":"ice","liters":L,"gallons":gal,"CO2_kg":co2_kg}
