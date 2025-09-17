# EcoCycle
Tiny R&D tool to estimate **trip energy, mpg(e), and CO₂** with a simple drive cycle and **regen**.

## Quick start (in Codespaces)
```bash
pip install -e .
pytest
ecocycle quick --mass-kg 85 --CdA-m2 0.25 --c-rr 0.006 --eta-drive 0.9 --eta-regen 0.6 --max-regen-kW 1.5 --kind ev

### 3) `src/ecocycle/__init__.py`
```python
__all__ = ["physics", "cycles"]

## Results (sample run)

```json
{
  "net_Wh": 17.9501,
  "traction_Wh": 16.9323,
  "regen_Wh": 0.8636,
  "dist_km": 3.70,
  "Wh_per_km": 4.8514,
  "kind": "ev",
  "grid_kWh": 0.0180
}
