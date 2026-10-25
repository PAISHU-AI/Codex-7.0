months = [
    {"month": "M1", "orders": 1000, "price": 100, "unit_variable": 20, "fixed": 60000},
    {"month": "M2", "orders": 1200, "price": 95, "unit_variable": 22, "fixed": 65000},
    {"month": "M3", "orders": 1100, "price": 105, "unit_variable": 23, "fixed": 62000},
]
results = []
for month in months:
    revenue = month["orders"] * month["price"]
    variable = month["orders"] * month["unit_variable"]
    result = revenue - variable - month["fixed"]
    results.append(result)
    print(month["month"], "revenue", revenue, "variable", variable, "fixed", month["fixed"], "result", result)
assert results == [20000, 22600, 28200]
bridges = []
for old, new in zip(months, months[1:]):
    bridge = [
        (new["orders"] - old["orders"]) * (old["price"] - old["unit_variable"]),
        new["orders"] * (new["price"] - old["price"]),
        -new["orders"] * (new["unit_variable"] - old["unit_variable"]),
        -(new["fixed"] - old["fixed"]),
    ]
    delta = (new["orders"] * (new["price"] - new["unit_variable"]) - new["fixed"]) - (old["orders"] * (old["price"] - old["unit_variable"]) - old["fixed"])
    assert sum(bridge) == delta
    bridges.append(bridge)
    print(old["month"], "to", new["month"], "volume/price/unit-variable/fixed", bridge, "delta", delta, "residual", delta - sum(bridge))
assert bridges == [[16000, -6000, -2400, -5000], [-7300, 11000, -1100, 3000]]
print("SYNTHETIC_ONLY; accounting bridge is not causal proof; omitted real-world costs remain unknown")
