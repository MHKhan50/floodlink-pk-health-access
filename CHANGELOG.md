# Changelog

## 0.4.0 (6 December 2026)

- `notebooks/kaggle_floodlink_v04_edge_population.ipynb`: flood polygons shrunk by 10 and 20 m, and people counted with WorldPop 2020 (constrained, 100 m) assigned to the nearest settlement within 5 km; results in `results/kaggle-2026-12-06-v04/`. Across seven settings 0.9 to 5.2 million people (8% to 47%) lose road access to every mapped health facility.

## 0.3.0 (5 December 2026)

- `notebooks/kaggle_floodlink_v03_sensitivity.ipynb`: three closure rules (touches water, midpoint in water, start/midpoint/end in water); results in `results/kaggle-2026-12-05-v03/`.

## 0.2.0 (4 December 2026)

- `floodlink_pk.network`: road graph from real polylines, multi-source shortest road distance (SciPy), snapping of points to the network, access summary and flooded length by road class. Optional extra `[real]` (numpy, scipy); the core package still has no dependencies.
- `notebooks/kaggle_floodlink_v02.ipynb`: first real-data run on Kaggle with the UNOSAT Sindh water extent of 31 August 2022 and OpenStreetMap roads, health facilities and settlements (HOT exports on HDX), downloaded at run time with checksums.

## 0.1.0 — 2026-11-09

- Initial reproducible synthetic road-link exposure benchmark.
- Added standard-library MLP, grouped scenario split and calibration metrics.
- Added synthetic graph accessibility sensitivity experiment.
- Added real-data CSV schema, source catalogue, methodology and limitations.
- No Pakistan geospatial source data or empirical performance claims are included.
