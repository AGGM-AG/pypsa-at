# OSM-AT electricity grid archive

Content contract of the `osm` dataset versions `*-at`. The text is also the description of the
Zenodo record. Requirements: F-EG-01 in `specs/domains/electricitygrid.md`.

The archive is the prebuilt PyPSA-Eur electricity network, limited to the countries of PyPSA-AT, plus
the Austrian 110 kV grid. PyPSA-AT reads its complete electricity grid from this archive.

## Version

| Version | PyPSA-Eur network | OSM extract of the Austrian grid |
|---|---|---|
| 0.4-at (Zenodo record 25721059) | 0.8 (Zenodo record 23896564) | 2026-12-28 |

The extract date is the entry `timestamp_osm_base` in the raw files.

## What is in

- **Countries:** AL, AT, BA, BE, BG, CH, CZ, DE, DK, EE, ES, FI, FR, GB, GR, HR, HU, IE, IT, LT, LU, LV,
  ME, MK, NL, NO, PL, PT, RO, RS, SE, SI, SK, XK.
- **All countries, from PyPSA-Eur:** AC lines, buses and transformers from 220 to 750 kV, and every HVDC
  link with its converters and both end buses, whatever its voltage.
- **Austria, from OpenStreetMap:** domestic 110 kV lines, their substations, and the transformers to the
  220 and 380 kV level.

| File | Columns after the id |
|---|---|
| `buses.csv` | `voltage` (kV), `dc`, `symbol`, `under_construction`, `tags`, `x`, `y`, `country`, `geometry`, `operator`, `operator_clean`, `tag_frequency` |
| `lines.csv` | `bus0`, `bus1`, `voltage` (kV), `circuits`, `length` (m), `underground`, `under_construction`, `tags`, `geometry`, `operator`, `operator_clean`, `tag_frequency` |
| `links.csv` | `bus0`, `bus1`, `voltage` (kV), `p_nom` (MW), `length` (m), `underground`, `under_construction`, `tags`, `geometry` |
| `converters.csv` | `bus0`, `bus1`, `voltage` (kV), `p_nom` (MW), `geometry` |
| `transformers.csv` | `bus0`, `bus1`, `voltage_bus0`, `voltage_bus1` (kV), `s_nom` (MVA), `geometry` |
| `osm_raw_at.zip` | raw Overpass API files of Austria and Denmark |
| `map.html` | interactive map of the archive |

`tags` lists the OSM objects of an asset. `operator` and `tag_frequency` are the original OSM values,
`operator_clean` is a uniform operator name. These three columns are filled for assets in Austria only.

## What is out

- Railway traction in Austria: assets whose frequency tag has a value between 10 and 25 Hz and no 50 Hz,
  and assets of ÖBB-Infrastruktur without a frequency tag. A traction substation stays if a 50 Hz line
  ends there.
- Lines below 220 kV outside Austria and across the Austrian border.
- Buses without a line or transformer in the Austrian 110 kV grid.
- Transformers to 220 or 380 kV at stations that the PyPSA-Eur network does not have. They are listed in
  `data/pypsa-at/osm_transformer_exceptions.csv` of the PyPSA-AT repository.
- Transformers that the upstream scripts place where a 220 kV line passes a 110 kV station without a
  220 kV substation in OpenStreetMap. In 0.4-at these are four points on the lines `relation/3948322`
  (three) and `relation/3948324` (one).

## Rebuild

`osm_raw_at.zip` and the PyPSA-Eur network are the only grid data needed. Set `data.osm` to
`source: build` with the version of the archive and run the rule `build_osm_network_at`; the result equals
the published CSV files. The Danish raw data is needed only because the upstream scripts expect an HVDC link.

## Licence

Open Database License (ODbL) 1.0, © OpenStreetMap contributors. The prebuilt network is by the
PyPSA-Eur developers: Xiong et al. (2025), https://doi.org/10.1038/s41597-025-04550-7.
