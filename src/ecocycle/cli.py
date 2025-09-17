from __future__ import annotations
import argparse, json, csv
import numpy as np
from .physics import wheel_power_total, drivetrain_energy_wh, fuel_from_energy_wh
from . import cycles

def run_cycle(v_mps, dt, mass_kg, CdA_m2, c_rr, grade, eta_drive, eta_regen, max_regen_kW):
    power_w = wheel_power_total(mass_kg, CdA_m2, c_rr, v_mps, grade, dt)
    net_wh, traction_wh, regen_wh = drivetrain_energy_wh(power_w, dt, eta_drive, eta_regen, max_regen_kW)
    dist_km = (v_mps.sum() * dt) / 1000.0
    wh_per_km = net_wh / max(dist_km, 1e-9)
    return power_w, dict(net_Wh=net_wh, traction_Wh=traction_wh, regen_Wh=regen_wh,
                         dist_km=dist_km, Wh_per_km=wh_per_km)

def main():
    ap = argparse.ArgumentParser(prog="ecocycle", description="Fuel/energy mini-sim with regen.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def add_common(p):
        p.add_argument("--mass-kg", type=float, required=True)
        p.add_argument("--CdA-m2", type=float, required=True)
        p.add_argument("--c-rr", type=float, default=0.006)
        p.add_argument("--grade", type=float, default=0.0)
        p.add_argument("--eta-drive", type=float, default=0.90)
        p.add_argument("--eta-regen", type=float, default=0.60)
        p.add_argument("--max-regen-kW", type=float, default=5.0)
        p.add_argument("--kind", choices=["ev","ice"], default="ev")
    p1 = sub.add_parser("quick", help="Run built-in cycle and print summary JSON.")
    add_common(p1)
    p1.add_argument("--cycle", choices=["simple_urban"], default="simple_urban")
    p2 = sub.add_parser("sweep", help="Sweep a parameter and write CSV (value, Wh_per_km).")
    add_common(p2)
    p2.add_argument("--vary", choices=["mass","CdA","c_rr","eta_drive","eta_regen"], required=True)
    p2.add_argument("--start", type=float, required=True)
    p2.add_argument("--stop", type=float, required=True)
    p2.add_argument("--steps", type=int, default=7)
    p2.add_argument("--out", type=str, default="sweep.csv")
    args = ap.parse_args()
    v_mps, dt = cycles.simple_urban()
    if args.cmd == "quick":
        _, stats = run_cycle(v_mps, dt, args.mass_kg, args.CdA_m2, args.c_rr, args.grade,
                             args.eta_drive, args.eta_regen, args.max_regen_kW)
        conv = fuel_from_energy_wh(stats["net_Wh"], kind=args.kind)
        out = {**stats, **conv}
        print(json.dumps(out, indent=2))
        return
    if args.cmd == "sweep":
        xs, ys = [], []
        grid = np.linspace(args.start, args.stop, args.steps)
        for val in grid:
            kw = dict(mass_kg=args.mass_kg, CdA_m2=args.CdA_m2, c_rr=args.c_rr,
                      grade=args.grade, eta_drive=args.eta_drive,
                      eta_regen=args.eta_regen, max_regen_kW=args.max_regen_kW)
            if args.vary == "mass": kw["mass_kg"] = val
            if args.vary == "CdA": kw["CdA_m2"] = val
            if args.vary == "c_rr": kw["c_rr"] = val
            if args.vary == "eta_drive": kw["eta_drive"] = val
            if args.vary == "eta_regen": kw["eta_regen"] = val
            _, st = run_cycle(v_mps, dt, **kw)
            xs.append(val); ys.append(st["Wh_per_km"])
        with open(args.out, "w", newline="") as f:
            w = csv.writer(f); w.writerow([args.vary, "Wh_per_km"])
            w.writerows(zip(xs, ys))
        print(f"Wrote {args.out}")
