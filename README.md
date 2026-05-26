# FastBox Delivery System Simulator
**Assignment: Python Developer – Nexgensis Technologies**

---

## Problem Statement

Simulate one day of logistics operations for FastBox delivery company:
- Assign packages to the nearest delivery agent
- Calculate total distance each agent travels
- Generate a report identifying the most efficient agent

---

## How to Run

### Requirements
- Python 3.x (no external libraries needed — uses only `json`, `math`, `csv`, `sys`)

### Run with base case
```bash
python3 delivery_system.py base_case.json
```

### Run with any test case
```bash
python3 delivery_system.py test_cases/test_case_1.json
```

---

## Output

The program produces:
- **Console output** — assignments, distances, best agent
- **`report.json`** — structured delivery report
- **`top_performer.csv`** — best agent exported to CSV (bonus)
- **ASCII map** — visual grid of warehouses, agents, destinations (bonus)

### Sample Output (base_case.json)
```
Warehouses : ['W1', 'W2', 'W3']
Agents     : ['A1', 'A2', 'A3']
Packages   : 5

Package Assignments:
  A1 → ['P1', 'P4']
  A2 → ['P2', 'P5']
  A3 → ['P3']

Delivery Report:
  A1: 2 pkg(s), dist=121.21, eff=60.61
  A2: 2 pkg(s), dist=79.21, eff=39.60
  A3: 1 pkg(s), dist=14.14, eff=14.14

  ★ Best Agent: A3
```

---

## Logic & Assumptions

### 1. Package Assignment (nearest agent)
Each package is assigned to the agent **closest to its warehouse** using Euclidean distance:

```
distance = √((x2 - x1)² + (y2 - y1)²)
```

**Assumption:** If two agents are equidistant from a warehouse, Python's `min()` picks the first one by key order. This is consistent and deterministic.

### 2. Delivery Simulation
Each agent travels in sequence:
```
Agent Start → Warehouse → Destination (Package 1)
            → Warehouse → Destination (Package 2)
            ...
```
Agent position updates after each delivery.

**Assumption:** Agents handle their packages one at a time (sequential delivery). No parallel routing, which keeps the simulation simple and results verifiable.

### 3. Efficiency Score
```
efficiency = total_distance / packages_delivered
```
Lower efficiency score = better performance (less distance per package).

### 4. JSON Format Compatibility
The solution handles **two JSON formats** found in the test cases:
- **Dict format:** `"warehouses": {"W1": [0, 0]}`
- **List format:** `"warehouses": [{"id": "W1", "location": [0, 0]}]`

Both are auto-detected and normalized at load time.

### 5. Edge Cases Handled
- Agents with zero packages assigned (excluded from best-agent selection)
- `warehouse_id` and `warehouse` key variants both supported

---

## Bonus Features Implemented

| Bonus | Status |
|-------|--------|
| ASCII route visualization | ✅ Done |
| Export top performer to CSV | ✅ Done |
| Handles multiple JSON input formats | ✅ Done |
| Accepts any input file via command line | ✅ Done |

---

## Evaluation Criteria Coverage

| Criteria | Weight | Implementation |
|----------|--------|----------------|
| JSON parsing | 10% | Handles dict + list formats |
| Distance calculation | 20% | Euclidean formula in `euclidean()` |
| Agent-package assignment | 25% | `assign_packages()` — nearest agent to warehouse |
| Simulation & report | 25% | `simulate()` + `save_report()` |
| Code clarity & comments | 10% | Fully commented, sectioned code |
| Bonus creativity | 10% | ASCII map + CSV export |

---

## File Structure

```
fastbox_delivery/
├── delivery_system.py     ← Main solution
├── base_case.json         ← Base test input
├── test_cases/
│   ├── test_case_1.json
│   ├── ...
│   └── test_case_10.json
├── report.json            ← Generated after run
├── top_performer.csv      ← Generated after run
└── README.md              ← This file
```
