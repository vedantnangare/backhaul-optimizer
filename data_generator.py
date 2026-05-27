"""
Backhaul Optimization Project
Data Generator — US Freight Simulation
Based on ATRI 2024 cost benchmarks and BTS FAF5 regional freight flows
Author: Vedant Nangare | MBA + MS Supply Chain, UT Dallas
"""

import pandas as pd
import numpy as np
import random

# ─────────────────────────────────────────────
# MAJOR US LOGISTICS HUBS WITH COORDINATES
# ─────────────────────────────────────────────
CITIES = {
    "Chicago, IL":       (41.8781, -87.6298),
    "Dallas, TX":        (32.7767, -96.7970),
    "Los Angeles, CA":   (34.0522, -118.2437),
    "Atlanta, GA":       (33.7490, -84.3880),
    "New York, NY":      (40.7128, -74.0060),
    "Houston, TX":       (29.7604, -95.3698),
    "Phoenix, AZ":       (33.4484, -112.0740),
    "Seattle, WA":       (47.6062, -122.3321),
    "Denver, CO":        (39.7392, -104.9903),
    "Miami, FL":         (25.7617, -80.1918),
    "Memphis, TN":       (35.1495, -90.0490),
    "Indianapolis, IN":  (39.7684, -86.1581),
    "Louisville, KY":    (38.2527, -85.7585),
    "Kansas City, MO":   (39.0997, -94.5786),
    "Charlotte, NC":     (35.2271, -80.8431),
    "Columbus, OH":      (39.9612, -82.9988),
    "Nashville, TN":     (36.1627, -86.7816),
    "Portland, OR":      (45.5051, -122.6750),
    "San Antonio, TX":   (29.4241, -98.4936),
    "Detroit, MI":       (42.3314, -83.0458),
}

# ─────────────────────────────────────────────
# FREIGHT TYPES (Typical US supply chains)
# ─────────────────────────────────────────────
FREIGHT_TYPES = [
    "Consumer Goods",
    "Industrial Equipment",
    "Food & Beverage",
    "Automotive Parts",
    "Electronics",
    "Raw Materials",
    "Retail Merchandise",
    "Pharmaceuticals",
    "Packaging Materials",
    "Construction Supplies",
]

# ─────────────────────────────────────────────
# HAVERSINE DISTANCE FORMULA (miles)
# ─────────────────────────────────────────────
def haversine_distance(city1, city2):
    lat1, lon1 = CITIES[city1]
    lat2, lon2 = CITIES[city2]
    R = 3958.8  # Earth radius in miles
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return round(2 * R * np.arcsin(np.sqrt(a)), 1)


# ─────────────────────────────────────────────
# MAIN DATA GENERATOR
# ─────────────────────────────────────────────
def generate_shipment_data(n_shipments=500, seed=42):
    """
    Generates realistic US freight shipment data.
    Based on ATRI 2024 Operational Cost Benchmarks:
    - Average cost per loaded mile: $2.25
    - Average empty mile rate: 16.7% to 29%
    - Average truck capacity: 42,000 lbs
    """
    np.random.seed(seed)
    random.seed(seed)

    city_list = list(CITIES.keys())
    records = []

    for i in range(n_shipments):
        origin = random.choice(city_list)
        destination = random.choice([c for c in city_list if c != origin])

        distance = haversine_distance(origin, destination)

        # Freight details
        freight_type = random.choice(FREIGHT_TYPES)
        load_weight = round(np.random.uniform(8000, 42000), 0)  # lbs
        load_volume = round(np.random.uniform(800, 2500), 0)    # cubic feet

        # Cost model — ATRI 2024 benchmarks
        cost_per_loaded_mile = round(np.random.uniform(2.10, 2.80), 2)
        outbound_cost = round(distance * cost_per_loaded_mile, 2)

        # Return trip — empty or loaded?
        # Industry average: ~29% of trucks return empty
        is_return_empty = np.random.random() < 0.29
        return_status = "Empty" if is_return_empty else "Loaded"
        empty_miles = distance if is_return_empty else 0
        empty_cost = round(empty_miles * 1.69, 2)  # ATRI avg deadhead cost/mile

        # CO2 calculation (EPA: avg truck emits 0.000161 metric tons CO2/mile)
        outbound_co2 = round(distance * 0.000161, 4)
        empty_co2 = round(empty_miles * 0.000161, 4)

        # Month and quarter for time-series analysis
        month = random.randint(1, 12)
        quarter = (month - 1) // 3 + 1

        records.append({
            "Shipment_ID":         f"SHP-{str(i+1).zfill(4)}",
            "Origin":              origin,
            "Destination":         destination,
            "Distance_Miles":      distance,
            "Freight_Type":        freight_type,
            "Load_Weight_lbs":     load_weight,
            "Load_Volume_cuft":    load_volume,
            "Cost_Per_Mile":       cost_per_loaded_mile,
            "Outbound_Cost_USD":   outbound_cost,
            "Return_Status":       return_status,
            "Empty_Miles":         empty_miles,
            "Empty_Trip_Cost_USD": empty_cost,
            "Total_Trip_Cost_USD": round(outbound_cost + empty_cost, 2),
            "Outbound_CO2_tons":   outbound_co2,
            "Empty_CO2_tons":      empty_co2,
            "Month":               month,
            "Quarter":             f"Q{quarter}",
        })

    df = pd.DataFrame(records)
    return df


if __name__ == "__main__":
    df = generate_shipment_data(500)
    df.to_csv("shipment_data.csv", index=False)
    print(f"Generated {len(df)} shipments")
    print(f"Empty trips: {(df['Return_Status'] == 'Empty').sum()}")
    print(f"Total empty miles: {df['Empty_Miles'].sum():,.0f}")
    print(f"Total wasted cost: ${df['Empty_Trip_Cost_USD'].sum():,.2f}")
