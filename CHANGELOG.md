# Changelog

## 0.2.0 (in progress)

- `floodlink_pk.network`: road graph from real polylines, multi-source shortest road distance (SciPy), snapping of points to the network, access summary and flooded length by road class. Optional extra `[real]` (numpy, scipy); the core package still has no dependencies.
- `notebooks/kaggle_floodlink_v02.ipynb`: first real-data run on Kaggle with the UNOSAT Sindh water extent of 31 August 2022 and OpenStreetMap roads, health facilities and settlements (HOT exports on HDX), downloaded at run time with checksums.

## 0.1.0 — 2026-11-09

- Initial reproducible synthetic road-link exposure benchmark.
- Added standard-library MLP, grouped scenario split and calibration metrics.
- Added synthetic graph accessibility sensitivity experiment.
- Added real-data CSV schema, source catalogue, methodology and limitations.
- No Pakistan geospatial source data or empirical performance claims are included.
