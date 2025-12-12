import json
import random
import math

# ====================================================================
# Configuration
# ====================================================================

# Bounding Box: Central Bishkek (Approx: Ibraimova–Chuy–Moskovskaya–Isanova)
BBOX = {
    "min_lat": 42.8650,
    "max_lat": 42.8800,
    "min_lon": 74.5850,
    "max_lon": 74.6200
}

COUNTS = {
    "nodes": (80, 110),      # Requirements: 60-120
    "edges": (60, 90),       # Requirements: 50-100
    "key_points": 6,         # Requirements: 5-7
    "traffic_events": 12     # Requirements: 10-15
}

TRAFFIC_SPEED_RANGE = (5, 10)
DEFAULT_SPEED = 50

# ====================================================================
# Helpers
# ====================================================================

def get_random_coords():
    lat = random.uniform(BBOX["min_lat"], BBOX["max_lat"])
    lon = random.uniform(BBOX["min_lon"], BBOX["max_lon"])
    return round(lat, 6), round(lon, 6)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def save_json(filename, data):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Generated {filename} with {len(data)} items.")

# ====================================================================
# Generators
# ====================================================================

def generate_nodes():
    count = random.randint(*COUNTS["nodes"])
    nodes = []
    for i in range(1, count + 1):
        lat, lon = get_random_coords()
        nodes.append({
            "id": i,
            "lat": lat,
            "lon": lon
        })
    return nodes

def generate_edges(nodes):
    count = random.randint(*COUNTS["edges"])
    edges = []
    
    # Ensure some connectivity by connecting closest nodes partially
    # But for mock data, mostly random connections within distance threshold is fine
    
    generated_edges_count = 0
    node_ids = [n["id"] for n in nodes]
    
    # Pre-calculate distances could be expensive O(N^2), but N is small (100) -> 10000 ops, trivial.
    
    possible_connections = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            n1 = nodes[i]
            n2 = nodes[j]
            dist = haversine(n1["lat"], n1["lon"], n2["lat"], n2["lon"])
            if 50 <= dist <= 400: # Allow slightly longer to ensure connections
                possible_connections.append((n1, n2, dist))
                
    # Shuffle and pick
    random.shuffle(possible_connections)
    selected_connections = possible_connections[:count]
    
    for idx, (n1, n2, dist) in enumerate(selected_connections):
        road_type = random.choices(
            ["primary", "secondary", "residential"], 
            weights=[0.2, 0.3, 0.5]
        )[0]
        
        edges.append({
            "id": idx + 1,
            "start_node": n1["id"],
            "end_node": n2["id"],
            "length_m": round(dist, 1),
            "speed_kmh": DEFAULT_SPEED,
            "road_type": road_type,
            "geometry": [
                [n1["lat"], n1["lon"]],
                [n2["lat"], n2["lon"]]
            ]
        })
        
    return edges

def generate_key_points():
    # 2-3 ambulance/hospital, 3-4 call_point. Total 6.
    types_pool = ["hospital", "ambulance_station", "hospital", "call_point", "call_point", "call_point"]
    
    key_points = []
    for idx, raw_type in enumerate(types_pool):
        lat, lon = get_random_coords()
        key_points.append({
            "name": f"Point_{idx+1}_{raw_type}",
            "lat": lat,
            "lon": lon,
            "type": raw_type
        })
    return key_points

def generate_traffic(edges):
    # 10-15 events
    count = COUNTS["traffic_events"]
    potential_edges = [e for e in edges] # Copy
    random.shuffle(potential_edges)
    selected = potential_edges[:count]
    
    traffic_events = []
    for edge in selected:
        traffic_events.append({
            "edge_id": edge["id"],
            "traffic_speed_kmh": random.randint(*TRAFFIC_SPEED_RANGE),
            "severity": random.choice(["medium", "high"])
        })
    return traffic_events

# ====================================================================
# Main
# ====================================================================

def main():
    print("====================================================================")
    print("BOUNDING BOX (Bishkek Center):")
    print(json.dumps(BBOX, indent=2))
    print("====================================================================")
    
    print("\n1) Generating Nodes...")
    nodes = generate_nodes()
    save_json('road_nodes.json', nodes)
    
    print("\n2) Generating Edges...")
    edges = generate_edges(nodes)
    save_json('road_edges.json', edges)
    
    print("\n3) Generating Key Points...")
    key_points = generate_key_points()
    save_json('key_points.json', key_points)
    
    print("\n4) Generating Traffic...")
    traffic = generate_traffic(edges)
    save_json('traffic.json', traffic)

    print("\nDone! All files generated.")

if __name__ == "__main__":
    main()
