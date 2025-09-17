import csv, sys
import matplotlib.pyplot as plt

x, y = [], []
with open("sweep.csv") as f:
    r = csv.reader(f)
    hdr = next(r)
    for row in r:
        x.append(float(row[0]))
        y.append(float(row[1]))

plt.figure()
plt.plot(x, y, marker="o")
plt.xlabel(hdr[0])
plt.ylabel("Wh_per_km")
plt.title("EcoCycle Sweep")
plt.grid(True)
plt.savefig("cda_sweep.png", dpi=140, bbox_inches="tight")
print("Wrote cda_sweep.png")
