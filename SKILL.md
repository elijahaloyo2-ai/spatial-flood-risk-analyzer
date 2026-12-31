---
name: spatial-flood-risk-analyzer
description: Geospatial flood susceptibility and terrain risk assessment tool that evaluates land parcels using elevation, slope, river/waterbody proximity, and drainage metrics to classify flood exposure and generate risk reports.
---

# Spatial Flood Risk & Terrain Susceptibility Analyzer

This skill performs automated geospatial flood hazard and terrain risk assessments for land parcels, real estate portfolios, and infrastructure planning datasets.

## Prerequisites & Setup

Ensure Python 3.9+ is installed, then install the required dependencies:

```bash
pip install -r requirements.txt
```

## Available Scripts

All scripts are located in the `scripts/` directory:

1. **`scripts/assess_flood_risk.py` (Primary Execution Script):** Loads land parcel polygons (`.geojson`, `.json`, or `.csv`), computes spatial distance to waterbodies/rivers, evaluates terrain elevation and slope susceptibility, assigns a composite `flood_risk_score` (0–100) and `risk_category` (`Low`, `Moderate`, `High`, `Critical`), and exports an enriched GeoJSON/CSV plus a structured JSON summary.
2. **`scripts/generate_sample_basin.py`:** Generates synthetic sample parcel polygons and a river/waterbody network (`data/sample_parcels.geojson` and `data/waterbodies.geojson`) for testing and demonstration.

## Usage Instructions

### 1. Run Flood Risk Assessment
To evaluate flood susceptibility on a parcel dataset (if `--input` is omitted, the script generates and evaluates a realistic sample river basin dataset automatically):

```bash
python scripts/assess_flood_risk.py --input path/to/parcels.geojson --water path/to/waterbodies.geojson --output flood_assessed_parcels.geojson
```

**Arguments:**
* `--input` (Optional): Path to input parcel `.geojson`, `.json`, or `.csv` file. If omitted, generates a 20-parcel sample watershed dataset.
* `--water` (Optional): Path to river/waterbody `.geojson` or `.json` file for dynamic spatial distance calculation. If omitted, uses existing `dist_to_water_m` column or generates a sample river corridor.
* `--output` (Optional): Path to save the assessed output file (`.geojson` or `.csv`). Defaults to `flood_assessed_parcels.geojson`.
* `--buffer-high` (Optional): High-risk riparian buffer threshold in meters. Defaults to `150.0`.

### Input Schema
The script works seamlessly with standard geospatial parcel files:
* **Geometry (for GeoJSON):** Polygon or MultiPolygon parcel boundaries (automatically projected to metric UTM coordinates for accurate distance calculations).
* **`elevation_m` (float, optional):** Mean parcel elevation above sea level or local datum in meters (defaults to synthetic terrain values if absent).
* **`slope_deg` (float, optional):** Mean terrain slope in degrees (defaults to `2.5` if absent).
* **`dist_to_water_m` (float, optional):** Pre-computed distance to nearest river/waterbody in meters (automatically computed from `--water` geometry if provided).
* **`parcel_id` (string, optional):** Unique identifier for each parcel.

### 2. Generate Sample Watershed Data (Optional)
To generate standalone sample parcel and river GeoJSON files for testing:

```bash
python scripts/generate_sample_basin.py --out-dir data
```

## Output Format
* Exports the enriched spatial dataset containing `dist_to_water_m`, `flood_risk_score` (0–100), `risk_category` (`Low`, `Moderate`, `High`, `Critical`), and `recommended_mitigation` columns.
* Prints a structured JSON summary to `stdout` with parcel counts by risk tier, average risk score, high-exposure parcel IDs, and output file path.
