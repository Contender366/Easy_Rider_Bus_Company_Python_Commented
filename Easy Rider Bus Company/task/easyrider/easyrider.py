import json
import re
from collections import Counter
import itertools as it

data = json.loads(input())

# Initialize error counters
errors = {
    "bus_id": 0,
    "stop_id": 0,
    "stop_name": 0,
    "next_stop": 0,
    "stop_type": 0,
    "a_time": 0
}

# Regex patterns
stop_name_pattern = re.compile(r'^[A-Z][a-z]+(?: [A-Z][a-z]+)* (Road|Avenue|Boulevard|Street)$')
time_pattern = re.compile(r'^([01]\d|2[0-3]):([0-5]\d)$')
stop_type_pattern = re.compile(r'^[SOF]?$')  # can be '', 'S', 'O', or 'F'

for record in data:
    # bus_id
    if not isinstance(record.get("bus_id"), int):
        errors["bus_id"] += 1

    # stop_id
    if not isinstance(record.get("stop_id"), int):
        errors["stop_id"] += 1

    # stop_name
    name = record.get("stop_name")
    if not isinstance(name, str) or name == "" or not stop_name_pattern.fullmatch(name):
        errors["stop_name"] += 1

    # next_stop
    if not isinstance(record.get("next_stop"), int):
        errors["next_stop"] += 1

    # stop_type
    stype = record.get("stop_type")
    if not isinstance(stype, str) or not stop_type_pattern.fullmatch(stype):
        errors["stop_type"] += 1

    # a_time
    atime = record.get("a_time")
    atime_iter = iter(record.get("a_time"))
    if not isinstance(atime, str) or not time_pattern.fullmatch(atime):
        errors["a_time"] += 1

from collections import defaultdict
bus_routes = defaultdict(list)

for record in data:
    bus_routes[record["bus_id"]].append(record)

for bus_id, stops in bus_routes.items():
    prev_time = None
    for stop in stops:
        curr_time = stop["a_time"]
        if prev_time is not None and curr_time <= prev_time:
            errors["a_time"] += 1
            break  # stop checking this bus line
        prev_time = curr_time

# Output
total = sum(errors.values())
print(f"Type and field validation: {total} errors")
for k, v in errors.items():
    print(f"{k}: {v}")

bus_lines = {}  # key = bus_id, value = list of stop names (or count)
for record in data:
    bus_id = record.get("bus_id")
    if isinstance(bus_id, int):  # only valid bus_id
        bus_lines.setdefault(bus_id, []).append(record.get("stop_name"))

print()

print("\nLine names and number of stops:")
for bus_id, stops in bus_lines.items():
    print(f"bus_id: {bus_id} stops: {len(stops)}")

stops = {}
for record in data:
    bus_id = record.get("bus_id")
    stops.setdefault(bus_id, []).append(record.get("stop_type"))

for line, types in stops.items():
    if types.count("S") != 1 or types.count("F") != 1:
        print("There is no start or end stop for the line:", line)
        exit()

print()

print(
    "Start stops:",
    sum(v.count("S") for v in stops.values()),
    sorted([x.get("stop_name") for x in data if x.get("stop_type") == "S"])
)

# count how many times each stop appears across all lines
stop_counts = Counter(
    stp
    for stps in bus_lines.values()
    for stp in stps
)

# transfer stops: appear at least twice
transfer_stops = sorted(
    stop for stop, count in stop_counts.items() if count >= 2
)

print(
    "Transfer stops:",
    len(transfer_stops),
    transfer_stops
)

stops_list = sorted(list(set([x.get("stop_name") for x in data if x.get("stop_type") == "F"])))
print(
    "Finish stops:",
    len(stops_list),
    stops_list
)

on_demand_list = sorted(
    list(
        set([x.get("stop_name") for x in data if x.get("stop_type") == "O"])
    )
)
print(
    "On demand stops:",
    len(on_demand_list),
    on_demand_list
)
