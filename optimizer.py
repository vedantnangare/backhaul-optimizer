"""
Backhaul Optimization Engine
Greedy Lane-Matching Algorithm
Matches empty return trips with available backhaul loads to minimize deadhead miles
Author: Vedant Nangare | MBA + MS Supply Chain, UT Dallas
"""

import pandas as pd
import numpy as np


# ─────────────────────────────────────────────
# CORE OPTIMIZER
# ─────────────────────────────────────────────
def run_backhaul_optimization(df):
    """
    Greedy matching algorithm:
    For each empty return trip, find an available outbound load
    whose origin is the current truck's destination (or within threshold).
    Marks matched pairs and calculates savings.
    """

    df = df.copy()
    df["Backhaul_Match"] = "No Match"
    df["Backhaul_Partner_ID"] = None
    df["Savings_USD"] = 0.0
    df["CO2_Saved_tons"] = 0.0
    df["Optimized_Return_Status"] = df["Return_Status"]

    # Separate empty returns and potential backhaul loads
    empty_trips = df[df["Return_Status"] == "Empty"].copy()

    # Not all loaded shipments are available for backhaul —
    # ~55% have flexible scheduling (industry-realistic constraint)
    np.random.seed(99)
    all_loaded = df[df["Return_Status"] == "Loaded"].copy()
    available_mask = np.random.random(len(all_loaded)) < 0.28
    available_loads = all_loaded[available_mask].copy()

    matched_loads = set()

    for idx, empty_trip in empty_trips.iterrows():
        truck_at = empty_trip["Destination"]  # truck is now at destination after delivery

        # Find loads whose origin matches where the truck currently is
        candidates = available_loads[
            (available_loads["Origin"] == truck_at) &
            (~available_loads.index.isin(matched_loads))
        ]

        if not candidates.empty:
            # Pick the candidate with highest distance (maximize utilization)
            best_match = candidates.loc[candidates["Distance_Miles"].idxmax()]

            # Calculate savings: avoided empty miles cost
            savings = empty_trip["Empty_Trip_Cost_USD"]
            co2_saved = empty_trip["Empty_CO2_tons"]

            # Update the empty trip row
            df.at[idx, "Backhaul_Match"] = "Matched"
            df.at[idx, "Backhaul_Partner_ID"] = best_match["Shipment_ID"]
            df.at[idx, "Savings_USD"] = round(savings, 2)
            df.at[idx, "CO2_Saved_tons"] = round(co2_saved, 4)
            df.at[idx, "Optimized_Return_Status"] = "Backhaul Loaded"

            matched_loads.add(best_match.name)

    return df


# ─────────────────────────────────────────────
# SUMMARY METRICS
# ─────────────────────────────────────────────
def compute_summary(df_optimized):
    total_shipments     = len(df_optimized)
    total_empty         = (df_optimized["Return_Status"] == "Empty").sum()
    total_matched       = (df_optimized["Backhaul_Match"] == "Matched").sum()
    match_rate          = round((total_matched / total_empty) * 100, 1) if total_empty > 0 else 0

    total_empty_miles   = df_optimized["Empty_Miles"].sum()
    miles_recovered     = df_optimized.loc[
                            df_optimized["Backhaul_Match"] == "Matched", "Empty_Miles"
                          ].sum()
    miles_remaining     = total_empty_miles - miles_recovered

    total_waste_cost    = df_optimized["Empty_Trip_Cost_USD"].sum()
    total_savings       = df_optimized["Savings_USD"].sum()
    remaining_cost      = total_waste_cost - total_savings

    total_empty_co2     = df_optimized["Empty_CO2_tons"].sum()
    co2_saved           = df_optimized["CO2_Saved_tons"].sum()

    return {
        "total_shipments":    total_shipments,
        "total_empty_trips":  int(total_empty),
        "trips_matched":      int(total_matched),
        "match_rate_pct":     match_rate,
        "total_empty_miles":  round(total_empty_miles, 0),
        "miles_recovered":    round(miles_recovered, 0),
        "miles_remaining":    round(miles_remaining, 0),
        "total_waste_cost":   round(total_waste_cost, 2),
        "total_savings_usd":  round(total_savings, 2),
        "remaining_cost_usd": round(remaining_cost, 2),
        "savings_pct":        round((total_savings / total_waste_cost) * 100, 1) if total_waste_cost > 0 else 0,
        "total_empty_co2":    round(total_empty_co2, 4),
        "co2_saved_tons":     round(co2_saved, 4),
    }


# ─────────────────────────────────────────────
# LANE-LEVEL ANALYSIS
# ─────────────────────────────────────────────
def lane_analysis(df):
    """
    Summarizes performance by Origin → Destination lane.
    Helps identify worst performing (most deadhead) lanes.
    """
    lane_df = df.groupby(["Origin", "Destination"]).agg(
        Total_Shipments  = ("Shipment_ID", "count"),
        Empty_Trips      = ("Return_Status", lambda x: (x == "Empty").sum()),
        Total_Empty_Miles= ("Empty_Miles", "sum"),
        Total_Waste_Cost = ("Empty_Trip_Cost_USD", "sum"),
        Avg_Distance     = ("Distance_Miles", "mean"),
    ).reset_index()

    lane_df["Empty_Rate_Pct"] = round(
        lane_df["Empty_Trips"] / lane_df["Total_Shipments"] * 100, 1
    )
    lane_df["Avg_Distance"] = round(lane_df["Avg_Distance"], 1)
    lane_df["Total_Waste_Cost"] = round(lane_df["Total_Waste_Cost"], 2)
    lane_df = lane_df.sort_values("Total_Waste_Cost", ascending=False)
    return lane_df


if __name__ == "__main__":
    from data_generator import generate_shipment_data
    df = generate_shipment_data(500)
    df_opt = run_backhaul_optimization(df)
    summary = compute_summary(df_opt)

    print("\n=== BACKHAUL OPTIMIZATION RESULTS ===")
    for k, v in summary.items():
        print(f"{k:25s}: {v}")
