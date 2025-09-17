from ecocycle import cycles

def test_cycle_shape():
    v, dt = cycles.simple_urban(120, 1.0)
    assert len(v) == 120 and dt == 1.0
