![System Architecture](assets/architecture.png)

# spatial-flood-risk-analyzer

Spatial Flood Risk & Terrain Susceptibility Analyzer

An automated geospatial flood hazard and terrain susceptibility pipeline built with GeoPandas, Shapely, and NumPy. It evaluates land parcels against river proximity, terrain elevation, and slope drainage metrics to compute a composite flood risk score (0–100), classify exposure tiers, and generate site-specific engineering mitigation recommendations.
AI Agent Ready: This tool is also packaged as an autonomous AI coding agent skill on Agensi.io (spatial-flood-risk-analyzer).

System Architecture

The pipeline processes spatial vector data in four modular stages:
1. Input Ingestion Layer: Accepts land parcel polygons (.geojson, .json, or .csv) alongside optional hydrology/river network geometries (waterbodies.geojson) and terrain attributes (elevation_m, slope_deg).
2. Spatial Processing Engine: Dynamically detects and projects geographic coordinates (EPSG:4326) into the local metric UTM Coordinate Reference System (CRS) via GeoPandas to compute accurate Euclidean distances (dist_to_water_m) from each parcel boundary to the nearest river corridor.
3. Multi-Criteria Susceptibility Model: Evaluates three physical flood drivers on a weighted 100-point scale:
	• Riparian Proximity Decay (0–50 pts): Exponential decay function based on distance to waterbodies relative to the high-risk buffer threshold (--buffer-high).
	• Relative Low-Lying Elevation (0–30 pts): Normalized topographic depression score identifying low-elevation ponding zones.
	• Slope & Surface Runoff Drainage (0–20 pts): Evaluates terrain flatness (slope_deg) where water retention and slow runoff increase inundation risk.
4. Risk Classification & Deliverables: Maps composite scores into four actionable tiers (Low, Moderate, High, Critical), attaches engineering mitigation guidance, exports an enriched .geojson or .csv layer, and outputs a structured JSON summary to stdout.

Repository Structure

Show Code
Download diagram SVG

Quick Start


1. Install Dependencies

bash
pip install -r requirements.txt
Use code with caution.

2. Run on Sample Watershed Data (Zero-Config Demo)

If no --input file is provided, the engine automatically generates a 20-parcel river basin dataset and runs a full assessment:
bash
python scripts/assess_flood_risk.py --output flood_assessed_parcels.geojson
Use code with caution.

3. Run on Custom Parcel & River Data

bash
python scripts/assess_flood_risk.py \
  --input data/parcels.geojson \
  --water data/waterbodies.geojson \
  --buffer-high 150 \
  --output outputs/flood_assessed_parcels.geojson
Use code with caution.

Output Schema


Column	Type	Description
parcel_id
	string	Unique identifier for the land parcel
dist_to_water_m
	float	Shortest metric distance (UTM) to nearest river/waterbody
elevation_m
	float	Mean parcel elevation in meters
slope_deg
	float	Mean terrain slope in degrees
flood_risk_score
	float	Composite susceptibility score (0.0 – 100.0)
risk_category
	string	Exposure tier: Low, Moderate, High, or Critical
recommended_mitigation
	string	Engineering & land-use resilience recommendation

Output SchemaExport to Sheets

Author

Elijah Aloyo — Geospatial Data Scientist & Developer (BSc Geoinformatics)
GitHub: @elijahaloyo2-ai
Agensi.io- https://www.agensi.io/creators/elijah-aloyo
