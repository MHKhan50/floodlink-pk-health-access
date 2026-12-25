# FloodLink-PK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24229218.svg)](https://doi.org/10.5281/zenodo.24229218)
[![tests](https://github.com/MHKhan50/floodlink-pk-health-access/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/floodlink-pk-health-access/actions/workflows/tests.yml)

**FloodLink-PK: A Pakistan Flood-Exposure and Emergency Road-Access Research Benchmark**  
Version: `0.1.0` · Release date: `2026-11-09` · Python: `3.9+` · Runtime dependencies: none

## Research problem

Pakistan's 2022 monsoon floods caused major transport and communications damage. The World Bank's Post-Disaster Needs Assessment estimated USD 3.3 billion in damage to transport and communications; Sindh accounted for close to 70% of total national damages and losses. UNOSAT's 31 August 2022 satellite assessment reported approximately 11,300 km² of detected floodwater in its analysed Sindh area and around 4.6 million people potentially exposed or living close to flooded areas. UNOSAT explicitly described that estimate as preliminary and not field-validated.

FloodLink-PK studies a downstream question that is different from flood segmentation itself:

> Can satellite-observed flood exposure and open geospatial covariates support calibrated road-link exposure estimates, and how sensitive are emergency healthcare accessibility estimates to uncertainty in those link predictions?

The proposed real-world study area is flood-affected Sindh, with a later extension to southern Punjab and Balochistan. The initial event window is the 2022 monsoon flood, because an open Pakistan-specific Sentinel-1 flood-map dataset is available from TU Wien for 10 August–23 September 2022.

## What this release contains

This is a reproducible research scaffold, not a completed Pakistan field study.

- A deterministic synthetic road-link scenario generator.
- A dependency-free, one-hidden-layer multilayer perceptron (MLP) for link-level flood-exposure classification.
- Scenario-grouped train/test splitting to reduce spatial/event leakage.
- Classification and probability-quality metrics: precision, recall, F1, ROC-AUC, Brier score and 10-bin expected calibration error.
- A small synthetic road-graph experiment comparing baseline, oracle-exposure and predicted-exposure accessibility.
- CSV schema validation for a future real-data feature table.
- Tests, methodology, data dictionary, real-data protocol, limitations and citation metadata.

No Pakistan road, hospital, population or flood raster is bundled. The synthetic generator is only for checking the code and experimental protocol. Its output must not be described as observed flood data or evidence of model performance in Pakistan.

## v0.2: first real-data run (4 December 2026)

`notebooks/kaggle_floodlink_v02.ipynb` (Kaggle, CPU, internet on, about 3 hours) downloads from HDX the UNOSAT
Sentinel-2 flood extent for Sindh on 31 August 2022 (layer `S2_20220831_FloodExtent_Sindh`: flood water only, not
permanent rivers) with its analysed-area layer, and the Humanitarian OpenStreetMap Team exports of roads, health
facilities and settlements. Settlements are limited to the area UNOSAT analysed; facilities anywhere in the study box
(lon 67.35–69.36, lat 26.71–28.29) count, since people may travel just outside it.

**Inputs.** Analysed area 25,520 km², of which 11,268 km² flood water (44%). 56,270 km of drivable OSM roads,
83 health facilities (66 hospitals), 2,885 settlements (2,641 villages, 172 hamlets, 61 towns, 11 cities); 2,875 lie
within 2 km of a mapped road.

**Roads touching flood water: 16,531 km, 29% of the network.**

| Road class | km | touching flood water |
|---|---|---|
| secondary | 1,248 | 36.6% |
| unclassified | 31,037 | 32.7% |
| tertiary | 4,138 | 31.2% |
| track | 2,816 | 29.4% |
| residential | 14,674 | 23.2% |
| primary | 860 | 21.0% |
| trunk | 1,333 | 15.4% |
| motorway | 165 | 0.6% |

**Access to health care with those roads closed** (2,875 settlements):

| | before | after | cut off |
|---|---|---|---|
| reach any health facility | 2,869 | 998 | **1,871 (65.2%)** |
| reach a hospital | 2,869 | 984 | **1,885 (65.7%)** |
| any facility within 25 km by road | 2,499 | 788 | |

Settlements cut off from every facility: hamlets 72.0%, villages 65.7%, towns 32.8%, cities 18.2%. Settlements that
still reach a facility travel a median 1.0 km further, and 58% of them have a longer trip.

**How to read this.** Closing every road segment that touches satellite-detected water is a stress test, so these
figures are an **upper bound**:
- raised roads and embankments can stay passable while the fields beside them are under water, and 10 m Sentinel-2
  pixels at a road edge can mark the road as flooded;
- clouds hide water from an optical satellite, which works the other way (missed flooding);
- OpenStreetMap is incomplete in rural Sindh: 83 facilities is surely fewer than exist, and missing roads or
  facilities change distances;
- flooded facilities are not removed, settlements are not weighted by population, and one date is one snapshot.

The direction is robust: smaller places lost access far more often than towns and cities, and minor roads flooded
more than trunk roads and motorways. The size of the effect is not yet a measured result.

## v0.3: how much does the closure rule matter? (5 December 2026)

`notebooks/kaggle_floodlink_v03_sensitivity.ipynb` reruns the same data with three rules for when a road segment is
closed. Inputs, checksums and outputs are in `results/kaggle-2026-12-05-v03/`.

![Map](results/kaggle-2026-12-05-v03/map.png)

| Closure rule | Roads closed | Cut off from any facility | Cut off from a hospital | Within 25 km of a facility after |
|---|---|---|---|---|
| touches flood water (v0.2, upper bound) | 16,531 km (29.4%) | 1,871 (65.2%) | 1,885 (65.7%) | 788 |
| midpoint in flood water | 12,089 km (21.5%) | 1,625 (56.6%) | 1,636 (57.0%) | 1,031 |
| start, midpoint and end in flood water | 8,918 km (15.8%) | **963 (33.6%)** | 968 (33.7%) | 1,488 |

The percentages are shares of the 2,875 settlements within 2 km of a mapped road.

**Share cut off from every facility, by settlement type:**

| Settlement type | touches | midpoint | all three points |
|---|---|---|---|
| hamlet | 72.0% | 67.3% | 43.5% |
| village | 65.7% | 57.0% | 33.6% |
| town | 32.8% | 21.3% | 9.8% |
| city | 18.2% | 9.1% | 0.0% |

What this shows:
1. **The headline number depends on the rule.** The share of settlements cut off ranges from 34% to 65%. Even under
   the strictest rule, where a segment counts as closed only if its start, midpoint and end are all under water, one
   settlement in three loses road access to every mapped health facility.
2. **The ranking does not depend on the rule.** Under every rule, hamlets and villages are cut off three to four times
   as often as towns, and cities least of all.
3. **Detours shrink, losses do not.** Settlements that stay connected travel a median 0.97 km further under the
   broadest rule and 0.12 km under the strictest. The main effect of the flood is loss of access, not longer trips.

## v0.4: edge pixels and population (6 December 2026)

`notebooks/kaggle_floodlink_v04_edge_population.ipynb` adds the two checks listed as open in v0.3: shrink the flood
polygons by 10 and 20 m (flood maps are least reliable at their edges), and count **people** rather than settlements,
using WorldPop 2020 (constrained, 100 m) assigned to the nearest mapped settlement within 5 km. 11.72 million people
live in the analysed area; 11.18 million (95.4%) are assigned to a settlement. Output in
`results/kaggle-2026-12-06-v04/`.

| Closure rule | Settlements cut off | People cut off | Share of people |
|---|---|---|---|
| touches water (v0.2, upper bound) | 65.2% | 5,221,413 | 46.8% |
| midpoint in water | 56.6% | 3,651,013 | 32.7% |
| start, midpoint and end in water | 33.6% | 1,691,163 | 15.1% |
| touches water, flood shrunk 10 m | 47.2% | 2,886,587 | 25.9% |
| midpoint in water, flood shrunk 10 m | 28.7% | 1,437,368 | 12.9% |
| touches water, flood shrunk 20 m | 31.5% | 1,583,656 | 14.2% |
| midpoint in water, flood shrunk 20 m | 20.3% | 886,670 | 7.9% |

What v0.4 shows:
1. **People are cut off less often than settlements.** Under every rule the share of people is about 0.4 to 0.7 times
   the share of settlements, because the places that lose access are mostly small villages and hamlets, while towns
   and cities, where more people live, keep it more often.
2. **Edge pixels matter as much as the closure rule.** Shrinking the flood edge by only 10 m lowers the people cut off
   under the "touches" rule from 5.2 to 2.9 million; 20 m lowers it to 1.6 million, close to the strictest rule.
   Thin slivers of water along road edges drive the upper bound.
3. **A defensible range rather than one number.** Across the seven settings, between 0.9 and 5.2 million people (8% to
   47%) lose road access to every mapped health facility. The strict and shrunk settings cluster at 0.9 to 1.7
   million (8% to 15%), which is the range we would report as the central estimate; the upper bound shows how much a
   naive overlay can overstate it.

**Still open before a paper:**
- check the 83 OSM facilities against an official facility list;
- add a second flood date to see recovery;
- validate the flood extent against a second sensor (the file contains Sentinel-1, Sentinel-2, Landsat 8 and VIIRS
  layers).

## Quick start (Mac / Python 3.9+)

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -v
python -m floodlink_pk.cli generate --output data/synthetic_segments.csv --scenarios 80 --segments-per-scenario 50 --seed 17
python -m floodlink_pk.cli experiment --output-dir outputs --seed 17
```

The default generator creates 4,000 synthetic road-link rows across 80 scenarios. The experiment holds out complete scenarios rather than randomly splitting individual links.

## CLI

```bash
# Generate a synthetic link table
PYTHONPATH=src python -m floodlink_pk.cli generate \
  --output data/synthetic_segments.csv \
  --scenarios 80 --segments-per-scenario 50 --seed 17

# Run the grouped MLP and synthetic graph-access experiment
PYTHONPATH=src python -m floodlink_pk.cli experiment \
  --output-dir outputs --seed 17 --epochs 55

# Check the schema of a future real-data CSV
PYTHONPATH=src python -m floodlink_pk.cli validate-real-data \
  --input path/to/real_road_segments.csv
```

## Research boundary and interpretation

The model target in the proposed real-data study is **satellite-observed flood exposure of a road segment**, not verified road closure. A road intersecting a flood polygon is not necessarily impassable. The graph experiment therefore makes an explicit simulation assumption: exposed links are treated as unavailable. This is a stress-test assumption, not a statement about actual road passability.

A defensible Pakistan result requires time-aligned satellite masks, road geometry, elevation, rainfall, soil-moisture covariates, population grids and healthcare-facility locations, plus independent observations of road closure/passability or travel time. The open sources identified in `docs/SOURCES.md` provide much of the geospatial foundation, but no national, time-stamped, independently verified road-closure or ambulance-travel-time dataset was identified for this release. Until such labels are secured, accessibility outputs must be presented as modelled scenarios rather than measured service disruption.

## Repository structure

```text
src/floodlink_pk/       Synthetic data, MLP, metrics, graph and CLI
 tests/                 Standard-library unit tests
 docs/                  Methodology, data dictionary, sources, limitations and real-data protocol
 data/templates/        Empty schema template for future observed road-link data
 outputs/               Created locally by the experiment command
```

## Reproducibility

- All random generators accept explicit seeds.
- Training and test sets are separated by `scenario_id`.
- The MLP is implemented using the Python standard library; no GPU is required.
- The generated data are synthetic and reproducible, but not calibrated to a particular district or flood event.
- Store raw source data outside this repository and record exact product version, acquisition date, CRS, processing steps and checksums before analysis.

## Licensing

The project code is released under the MIT License. External datasets retain their own terms. In particular, OpenStreetMap-derived databases carry ODbL obligations; TU Wien's Pakistan 2022 flood-map dataset is CC BY 4.0; WorldPop and ESA WorldCover products have their own attribution requirements. Do not relicense source data under this repository's MIT license. See `docs/SOURCES.md` and `docs/REAL_DATA_PROTOCOL.md`.

## Citation

Cite this software with the metadata in `CITATION.cff` (DOI: [10.5281/zenodo.24229218](https://doi.org/10.5281/zenodo.24229218)). No peer-reviewed publication is claimed for this version. Cite the source datasets and studies separately as listed in `docs/SOURCES.md`.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
