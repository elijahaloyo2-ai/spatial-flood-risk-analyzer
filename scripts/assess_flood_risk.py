import argparse
import json
import os
import sys
import numpy as np
import pandas as pd
import geopandas as gpd

sys.path.append(os.path.dirname(__file__))
from generate_sample_basin import build_sample_watershed


def classify_risk(score: float) -> tuple[str, str]:
    if score >= 75:
        return "Critical", "Restrict permanent residential construction; designate riparian buffer / retention wetland."
    if score >= 50:
        return "High", "Require elevated foundation plinths (+1.5m), engineered perimeter drainage, and flood insurance."
    if score >= 25:
        return "Moderate", "Install permeable paving, retention swales, and standard stormwater runoff channels."
    return "Low", "Standard development permitted; maintain natural surface drainage."


def compute_scores(df: pd.DataFrame, high_buffer_m: float) -> pd.DataFrame:
    dist = df["dist_to_water_m"].astype(float).clip(lower=0)
    elev = df["elevation_m"].astype(float)
    slope = df["slope_deg"].astype(float).clip(lower=0)

    prox_score = 50.0 * np.exp(-dist / max(high_buffer_m * 1.5, 50.0))

    elev_min, elev_max = elev.min(), elev.max()
    if elev_max > elev_min:
        elev_norm = 1.0 - ((elev - elev_min) / (elev_max - elev_min))
    else:
        elev_norm = 0.5
    elev_score = 30.0 * elev_norm

    slope_score = 20.0 * np.exp(-slope / 4.0)

    total_score = (prox_score + elev_score + slope_score).clip(0, 100).round(1)
    df["flood_risk_score"] = total_score

    categories = []
    mitigations = []
    for s in total_score:
        cat, mit = classify_risk(float(s))
        categories.append(cat)
        mitigations.append(mit)

    df["risk_category"] = categories
    df["recommended_mitigation"] = mitigations
    return df


def main():
    parser = argparse.ArgumentParser(description="Spatial Flood Risk & Terrain Susceptibility CLI")
    parser.add_argument("--input", type=str, default=None, help="Path to input parcel GeoJSON or CSV")
    parser.add_argument("--water", type=str, default=None, help="Path to waterbodies/rivers GeoJSON")
    parser.add_argument("--output", type=str, default="flood_assessed_parcels.geojson", help="Output file path")
    parser.add_argument("--buffer-high", type=float, default=150.0, help="High-risk riparian buffer in meters")
    args = parser.parse_args()

    water_gdf = None
    if args.water and os.path.exists(args.water):
        water_gdf = gpd.read_file(args.water)

    if args.input:
        if args.input.lower().endswith(".csv"):
            df = pd.read_csv(args.input)
        else:
            df = gpd.read_file(args.input)
    else:
        df, default_water = build_sample_watershed()
        if water_gdf is None:
            water_gdf = default_water

    if "parcel_id" not in df.columns:
        df["parcel_id"] = [f"FLD-{i+1:03d}" for i in range(len(df))]

    if "elevation_m" not in df.columns:
        df["elevation_m"] = 1150.0
    if "slope_deg" not in df.columns:
        df["slope_deg"] = 2.5

    if isinstance(df, gpd.GeoDataFrame) and water_gdf is not None:
        utm_crs = df.estimate_utm_crs()
        df_proj = df.to_crs(utm_crs)
        water_proj = water_gdf.to_crs(utm_crs)
        water_union = water_proj.geometry.union_all() if hasattr(water_proj.geometry, "union_all") else water_proj.geometry.unary_union
        df["dist_to_water_m"] = df_proj.geometry.distance(water_union).round(2)
    elif "dist_to_water_m" not in df.columns:
        df["dist_to_water_m"] = 250.0

    df = compute_scores(df, args.buffer_high)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    if args.output.lower().endswith(".csv") or not isinstance(df, gpd.GeoDataFrame):
        out_df = pd.DataFrame(df.drop(columns=["geometry"], errors="ignore"))
        out_df.to_csv(args.output, index=False)
    else:
        df.to_file(args.output, driver="GeoJSON")

    counts = df["risk_category"].value_counts().to_dict()
    high_risk_ids = df[df["risk_category"].isin(["High", "Critical"])]["parcel_id"].tolist()

    summary = {
        "status": "success",
        "total_parcels_analyzed": int(len(df)),
        "average_flood_risk_score": round(float(df["flood_risk_score"].mean()), 1),
        "risk_breakdown": {
            "Critical": int(counts.get("Critical", 0)),
            "High": int(counts.get("High", 0)),
            "Moderate": int(counts.get("Moderate", 0)),
            "Low": int(counts.get("Low", 0)),
        },
        "high_exposure_parcel_ids": high_risk_ids,
        "output_file": args.output,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
