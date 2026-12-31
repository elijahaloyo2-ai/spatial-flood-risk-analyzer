import argparse
import os
import geopandas as gpd
from shapely.geometry import LineString, Polygon, mapping


def build_sample_watershed():
    river = LineString([
        (34.440, -0.945),
        (34.455, -0.955),
        (34.470, -0.965),
        (34.485, -0.975),
    ])
    water_gdf = gpd.GeoDataFrame(
        [{"water_id": "RIV-01", "name": "Lower Basin River", "geometry": river}],
        crs="EPSG:4326",
    )

    parcel_features = []
    for i in range(1, 21):
        row = (i - 1) // 5
        col = (i - 1) % 5
        min_lng = 34.442 + (col * 0.008)
        max_lat = -0.946 - (row * 0.006)
        poly = Polygon([
            (min_lng, max_lat),
            (min_lng + 0.005, max_lat),
            (min_lng + 0.005, max_lat - 0.004),
            (min_lng, max_lat - 0.004),
            (min_lng, max_lat),
        ])
        elev = round(1135.0 + (abs(col - row) * 4.5) + (i * 0.4), 1)
        slope = round(0.8 + (abs(col - row) * 1.4), 1)
        parcel_features.append({
            "type": "Feature",
            "geometry": mapping(poly),
            "properties": {
                "parcel_id": f"FLD-{200 + i}",
                "elevation_m": elev,
                "slope_deg": slope,
                "land_use": "Residential" if i % 2 == 0 else "Agricultural",
            },
        })

    parcels_gdf = gpd.GeoDataFrame.from_features(parcel_features, crs="EPSG:4326")
    return parcels_gdf, water_gdf


def main():
    parser = argparse.ArgumentParser(description="Generate sample watershed parcels and river GeoJSON")
    parser.add_argument("--out-dir", type=str, default="data", help="Directory to save sample GeoJSON files")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    parcels_gdf, water_gdf = build_sample_watershed()

    parcels_path = os.path.join(args.out_dir, "sample_parcels.geojson")
    water_path = os.path.join(args.out_dir, "waterbodies.geojson")

    parcels_gdf.to_file(parcels_path, driver="GeoJSON")
    water_gdf.to_file(water_path, driver="GeoJSON")
    print(f"Generated {len(parcels_gdf)} parcels at {parcels_path} and water network at {water_path}")


if __name__ == "__main__":
    main()
