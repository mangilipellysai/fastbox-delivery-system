"""
FastBox Delivery System Simulator
Assignment: Python Mystery Delivery System
"""

import json
import math
import csv
import sys
import os


# ─────────────────────────────────────────
# STEP 1: Read & Parse JSON (supports both
#         list-of-dicts and dict-of-lists)
# ─────────────────────────────────────────
def load_data(filepath):
    with open(filepath, "r") as f:
        raw = json.load(f)

    # Normalize warehouses
    warehouses = {}
    if isinstance(raw["warehouses"], dict):
        for wid, loc in raw["warehouses"].items():
            warehouses[wid] = loc
    else:  # list format: [{"id":"W1","location":[0,0]}, ...]
        for w in raw["warehouses"]:
            warehouses[w["id"]] = w["location"]

    # Normalize agents
    agents = {}
    if isinstance(raw["agents"], dict):
        for aid, loc in raw["agents"].items():
            agents[aid] = loc
    else:
        for a in raw["agents"]:
            agents[a["id"]] = a["location"]

    # Packages are always a list
    packages = raw["packages"]

    return warehouses, agents, packages


# ─────────────────────────────────────────
# STEP 2: Euclidean Distance
# ─────────────────────────────────────────
def euclidean(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


# ─────────────────────────────────────────
# STEP 3: Assign each package to nearest
#         agent (agent ↔ warehouse distance)
# ─────────────────────────────────────────
def assign_packages(warehouses, agents, packages):
    assignments = {aid: [] for aid in agents}

    for pkg in packages:
        # support both "warehouse" and "warehouse_id" keys
        wid = pkg.get("warehouse") or pkg.get("warehouse_id")
        warehouse_loc = warehouses[wid]

        # find which agent is closest to this warehouse
        nearest_agent = min(
            agents,
            key=lambda aid: euclidean(agents[aid], warehouse_loc)
        )
        assignments[nearest_agent].append(pkg)

    return assignments


# ─────────────────────────────────────────
# STEP 4: Simulate delivery & compute
#         total distance per agent
# ─────────────────────────────────────────
def simulate(warehouses, agents, assignments):
    report = {}

    for aid, pkgs in assignments.items():
        agent_loc = agents[aid]
        total_dist = 0.0
        delivered = []

        for pkg in pkgs:
            wid = pkg.get("warehouse") or pkg.get("warehouse_id")
            warehouse_loc = warehouses[wid]
            dest = pkg["destination"]

            # agent travels: current position → warehouse → destination
            dist = euclidean(agent_loc, warehouse_loc) + euclidean(warehouse_loc, dest)
            total_dist += dist

            # agent is now at destination for the next package
            agent_loc = dest
            delivered.append(pkg["id"])

        count = len(delivered)
        efficiency = round(total_dist / count, 2) if count > 0 else 0

        report[aid] = {
            "packages_delivered": count,
            "packages": delivered,
            "total_distance": round(total_dist, 2),
            "efficiency": efficiency   # avg distance per package (lower = better)
        }

    # Best agent = lowest efficiency score (fewest km per package)
    active_agents = {a: v for a, v in report.items() if v["packages_delivered"] > 0}
    best = min(active_agents, key=lambda a: active_agents[a]["efficiency"]) if active_agents else None
    report["best_agent"] = best

    return report


# ─────────────────────────────────────────
# STEP 5: Save report to report.json
# ─────────────────────────────────────────
def save_report(report, output_path="report.json"):
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Report saved → {output_path}")


# ─────────────────────────────────────────
# BONUS: Export top performer to CSV
# ─────────────────────────────────────────
def export_top_performer(report, output_path="top_performer.csv"):
    best = report.get("best_agent")
    if not best:
        return
    data = report[best]
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["agent", "packages_delivered", "total_distance", "efficiency"])
        writer.writerow([best, data["packages_delivered"], data["total_distance"], data["efficiency"]])
    print(f"Top performer exported → {output_path}")


# ─────────────────────────────────────────
# BONUS: ASCII Route Visualizer (10x10 grid)
# ─────────────────────────────────────────
def ascii_map(warehouses, agents, packages):
    GRID = 10
    scale = 110  # map coords 0-110 → grid 0-9

    def to_grid(loc):
        x = min(int(loc[0] / scale * GRID), GRID - 1)
        y = min(int(loc[1] / scale * GRID), GRID - 1)
        return x, y

    grid = [["." for _ in range(GRID)] for _ in range(GRID)]

    for wid, loc in warehouses.items():
        x, y = to_grid(loc)
        grid[GRID - 1 - y][x] = "W"

    for aid, loc in agents.items():
        x, y = to_grid(loc)
        grid[GRID - 1 - y][x] = "A"

    for pkg in packages:
        x, y = to_grid(pkg["destination"])
        grid[GRID - 1 - y][x] = "D"

    print("\n── ASCII Route Map ──")
    print("  " + " ".join(str(i) for i in range(GRID)))
    for i, row in enumerate(grid):
        print(f"{GRID-1-i} " + " ".join(row))
    print("  W=Warehouse  A=Agent  D=Destination\n")


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
def main(input_file="base_case.json"):
    print(f"\n{'='*45}")
    print(f"  FastBox Delivery Simulator")
    print(f"  Input: {input_file}")
    print(f"{'='*45}")

    warehouses, agents, packages = load_data(input_file)

    print(f"Warehouses : {list(warehouses.keys())}")
    print(f"Agents     : {list(agents.keys())}")
    print(f"Packages   : {len(packages)}")

    # Show ASCII map (bonus)
    ascii_map(warehouses, agents, packages)

    assignments = assign_packages(warehouses, agents, packages)
    print("Package Assignments:")
    for aid, pkgs in assignments.items():
        ids = [p["id"] for p in pkgs]
        print(f"  {aid} → {ids if ids else 'No packages'}")

    report = simulate(warehouses, agents, assignments)

    print("\nDelivery Report:")
    for aid, info in report.items():
        if aid == "best_agent":
            continue
        print(f"  {aid}: {info['packages_delivered']} pkg(s), "
              f"dist={info['total_distance']}, eff={info['efficiency']}")
    print(f"\n  ★ Best Agent: {report['best_agent']}")

    save_report(report)
    export_top_performer(report)


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else "base_case.json"
    main(input_file)
