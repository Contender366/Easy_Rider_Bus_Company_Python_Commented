import json
import re
from collections import Counter, defaultdict
import itertools as it  # imported but not used; can be removed if unnecessary

# --------------------------------------------------
# Load input data (JSON array of bus stop records)
# --------------------------------------------------
data = json.loads(input())

# --------------------------------------------------
# Initialize counters for validation errors
# --------------------------------------------------
errors = {
    "bus_id": 0,
    "stop_id": 0,
    "stop_name": 0,
    "next_stop": 0,
    "stop_type": 0,
    "a_time": 0
}

# --------------------------------------------------
# Precompiled regex patterns for field validation
# --------------------------------------------------
# Stop name must start with a capital letter and end with a valid suffix
stop_name_pattern = re.compile(
    r'^[A-Z][a-z]+(?: [A-Z][a-z]+)* (Road|Avenue|Boulevard|Street)$'
)

# Arrival time must be in HH:MM (24-hour) format
time_pattern = re.compile(r'^([01]\d|2[0-3]):([0-5]\d)$')

# Stop type can be empty or one of S, O, F
stop_type_pattern = re.compile(r'^[SOF]?$')

# --------------------------------------------------
# Field-level validation for each record
# --------------------------------------------------
for record in data:
    # Validate bus_id
    if not isinstance(record.get("bus_id"), int):
        errors["bus_id"] += 1

    # Validate stop_id
    if not isinstance(record.get("stop_id"), int):
        errors["stop_id"] += 1

    # Validate stop_name
    name = record.get("stop_name")
    if not isinstance(name, str) or not stop_name_pattern.fullmatch(name):
        errors["stop_name"] += 1

    # Validate next_stop
    if not isinstance(record.get("next_stop"), int):
        errors["next_stop"] += 1

    # Validate stop_type
    stype = record.get("stop_type")
    if not isinstance(stype, str) or not stop_type_pattern.fullmatch(stype):
        errors["stop_type"] += 1

    # Validate arrival time format
    atime = record.get("a_time")
    if not isinstance(atime, str) or not time_pattern.fullmatch(atime):
        errors["a_time"] += 1

# --------------------------------------------------
# Group records by bus_id to validate arrival order
# --------------------------------------------------
bus_routes = defaultdict(list)
for record in data:
    bus_routes[record["bus_id"]].append(record)

# --------------------------------------------------
# Validate that arrival times increase along each route
# --------------------------------------------------
for bus_id, stops in bus_routes.items():
    previous_time = None
    for stop in stops:
        current_time = stop["a_time"]
        if previous_time is not None and current_time <= previous_time:
            errors["a_time"] += 1
            break  # stop checking this route after first error
        previous_time = current_time

# --------------------------------------------------
# Print validation results
# --------------------------------------------------
total = sum(errors.values())
print(f"Type and field validation: {total} errors")
for field, count in errors.items():
    print(f"{field}: {count}")

# --------------------------------------------------
# Count number of stops per bus line
# --------------------------------------------------
bus_lines = {}
for record in data:
    bus_id = record.get("bus_id")
    if isinstance(bus_id, int):
        bus_lines.setdefault(bus_id, []).append(record.get("stop_name"))

print("\nLine names and number of stops:")
for bus_id, stops in bus_lines.items():
    print(f"bus_id: {bus_id} stops: {len(stops)}")

# --------------------------------------------------
# Collect stop types per bus line
# --------------------------------------------------
stops = {}
for record in data:
    bus_id = record.get("bus_id")
    stops.setdefault(bus_id, []).append(record.get("stop_type"))

# Ensure each line has exactly one start and one finish stop
for line, types in stops.items():
    if types.count("S") != 1 or types.count("F") != 1:
        print("There is no start or end stop for the line:", line)
        exit()

# --------------------------------------------------
# Identify start stops
# --------------------------------------------------
print(
    "Start stops:",
    sum(v.count("S") for v in stops.values()),
    sorted(x.get("stop_name") for x in data if x.get("stop_type") == "S")
)

# --------------------------------------------------
# Identify transfer stops (shared by at least two lines)
# --------------------------------------------------
stop_counts = Counter(
    stop_name
    for stop_list in bus_lines.values()
    for stop_name in stop_list
)

transfer_stops = sorted(
    stop for stop, count in stop_counts.items() if count >= 2
)

print(
    "Transfer stops:",
    len(transfer_stops),
    transfer_stops
)

# --------------------------------------------------
# Identify finish stops
# --------------------------------------------------
finish_stops = sorted(
    {x.get("stop_name") for x in data if x.get("stop_type") == "F"}
)

print(
    "Finish stops:",
    len(finish_stops),
    finish_stops
)

# --------------------------------------------------
# Identify on-demand stops
# --------------------------------------------------
on_demand_stops = sorted(
    {x.get("stop_name") for x in data if x.get("stop_type") == "O"}
)

print(
    "On demand stops:",
    len(on_demand_stops),
    on_demand_stops
)
