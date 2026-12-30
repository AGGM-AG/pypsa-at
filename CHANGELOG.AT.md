# Changelog

All notable changes to PyPSA-AT are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Planned]

### Added
- Austrian gas distribution grid (F-GG-09, `mods.gas_distribution_grid_AT`): decentral gas heating draws from a low-pressure bus per region, which biomethane upgrading feeds. The grid ages in vintages; from 2030 the optimiser decides on reinvestment (525 EUR/kW, 3 %/a operation and maintenance) and on compressors back to the regional gas bus. The electricity distribution grid cost on Austrian decentral gas boilers is gone, except in Lungau and Osttirol. Capacity and age are an interim estimate. New table `evaluation/CSV/distribution_grids.csv` with capacity, changes and annual cost of the gas and electricity distribution grids
- TYNDP 2026 projects at the Austrian border enter the project register (F-EG-05): lines from the regions of their substations, and the NTC of every Austrian border rises with each project of the list that names it, domestic and German projects included. Austrian borders have no NTC lower bound any more. New dataset `tyndp-projects`; `data/pypsa-at/project_overrides.csv` has the columns `field` and `value` and can override any value
- Scenarios can use different custom clusterings (`clustering.administrative`) in one workflow: the KLIEN-weighted onwind profiles apply per run when Austria is clustered at NUTS2, and the clustering config reaches the scripts as rule params
- CO2 pipelines carry dense-phase CO2 (`sector.co2_network_liquefaction: true`): compression costs and electricity (0.1051 MWh/t) are counted. The cost entry `CO2 dense phase compression` comes from technology-data (AIT CO2Netz study)
- `patch_powerplants_set_at` rule restoring `Set="PP"` on the large German lignite condensing units

### Fixed
- HVDC links with ends below 220 kV are back in the electricity grid: Estlink 1 (350 MW), the East-West Interconnector (500 MW), SACOI (300 MW) and Gotland (260 MW)
- `retrieve_co2_prices` writes `date` as the first CSV column, so `build_co2_prices` no longer fails with `KeyError: 'price'` after the Instrat API reordered its fields
- Retrofitted H2 pipelines no longer double-count Austrian gas pipeline capacity: from 2030 up to the threshold year, gas plus retrofitted H2 capacity per corridor stays at the AGGM target ([#294](https://github.com/AGGM-AG/pypsa-at-planning/issues/294))

### Changed
- The clustering is set only with `clustering.administrative` (F-SP-01): `AT: 2` or `3`, `DE: 1` or `3`. The block `mods.modify_nuts3_shapes` is removed and no longer read
- The German macro regions of `DE5` have new codes (F-SP-07): `DEH` Baden-Württemberg, `DEJ` Bavaria, `DEK` Midwest, `DEL` Mideast, `DEM` North instead of `DE1` to `DE5`. A script that reads German regions from results has to follow
- The projects that PyPSA-DE adds to the German network development plan have their own folder and switch, `transmission_projects.include.nep_pypsa_de`; switching off `nep` alone no longer removes them
- Corsica is its own node: `FR1`; mainland France is now `FR0`. The SACOI link no longer connects mainland France with Italy. Region AT225 is fed by the 380 kV station Mellach instead of a 110 kV line
- New electricity grid archive `osm 0.4-at` (F-EG-01): the prebuilt PyPSA-Eur network 0.8 plus the Austrian 110 kV grid from an OSM extract of 2026-12-28. Content and rebuild: `data/pypsa-at/osm_at_archive.md`. The build fails without 110 kV in `electricity.voltages`
- Default `run.prefix` is `upstream-merge-v2026p11p1-365H`. The reduced CI test network sets the new switch `mods.full_network.enable: false` instead of relying on the prefix
- Austrian building heat demand follows the Heat Map **Transition** path by default (`mods.demand.update_heat_nea.scenario: Transition`); WEM stays available as a sensitivity. The 2040 Austrian heat Loads are about 0.80 of the 2025 level instead of about 0.95
- Austrian heat Loads are useful heat (F-HT-02): NEA 2025 final energy times the efficiency of the existing boilers, without cooling, with space heating corrected to the weather year by heating degree days. District-heat Loads include 13.9% network losses. Agriculture heat follows the NEA and the UBA path instead of a flat JRC-IDEES Load, and its electricity left the base load. All heat Loads have an hourly profile. All settings are in `mods.demand.update_heat_nea`; `mods.demand.enable` switches all demand updates in this group off; renamed keys, the old ones are no longer read: `demand.heat.apply_at_demand` → `mods.demand.update_heat_nea.enable`, `sector.heat_demand_scenario` → `mods.demand.update_heat_nea.scenario`
- Austrian district heat is distributed by the economic potential of the Heat Map and grows along it (F-HT-03): from 23 % of the useful heat in 2025 to 26.8 % in 2030 and 40.1 % in 2050 (`mods.demand.update_heat_nea.district_heat_share`), instead of about 23 % in every horizon. Every region with a network in the Heat Map network list has a district-heat bus, and the heating stock reads the same shares. New dataset `district-heat-at`
- Regulatory constraints follow common rules (F-RG-08): each has its own block with `enable` and `targets: {start year: value}`, a target applies from the first horizon at or after its start year and in every later horizon, and an enabled constraint that finds nothing to act on, or a target above what the model can reach, stops the run (the hydro target is reported instead). The EAG generation floors and the 1 GW electrolysis floor are rows of the corridor register; the hydro floor counts natural inflow weighted by the turbine efficiency (`natural_inflow`). The 2030 generation floors now also bind in 2040 and 2050. Renamed keys: `mods.net_zero_electricity` → `mods.rg_renewable_balance` and `mods.rg_domestic_fuels`; `solving.constraints.limits_volume_min` → `mods.rg_generation_solar`, `_wind`, `_hydro`, `_biomass`; the Austrian `limits_capacity_min.Link.H2 Electrolysis` entry → `mods.rg_electrolysis`
- One corridor register (`resources/<prefix>/<run>/corridors.csv`) carries the hydro and PEMMDB capacity bounds; the solve reads bounds only from it, applies them as named constraints with duals, and checks every row on the solved network (`corridors_check_{horizon}.csv`). Renamed keys: `mods.trajectories` → `mods.corridors`, `mods.PEMMDB_trajectories` → `mods.PEMMDB_corridors`. Austria and Germany get no PEMMDB rows; until the fleet follows PEMMDB, a fleet above its corridor is kept and reported. An enabled `adjustments` block fails the run next to the register
- Austrian industry demand in the base year follows the gate boundary: NEA 2025 final energy plus Energiebilanz 2025 non-energy use (without bitumen and lubricants) and the coal and coke delivered to the steel sites, with coke at its energy content and Gichtgas, Kokereigas and ambient heat left out (about 122 TWh instead of 80 TWh). New dataset `energiebilanz-at`; `nea-at` (`2025-v1`) and `energiebilanz-at` (`2025-v2`) are read from the Zenodo mirror (record 25479878; if the build reports missing items, delete the cached Energiebilanz file), with `source: build` regenerating them from the statistik.at ODS files; `industry.annual_demand_overrides.key_fallback` names the distribution key for sectors without their own
- Every block under `mods` starts with an `enable` toggle, and switching it off removes the inputs and rules of its feature. Renamed keys: `modify_nuts3_shapes` → `modify_nuts3_shapes.clustering`, `threshold_year_for_gas_grid_expansion` → `modify_brownfield_gas_network_AT.threshold_year`, `methane_pyrolysis.plasma` → `methane_pyrolysis.enable`, `existing_capacities.add_biogas_to_power_plants_AT` → `add_biogas_to_power_plants_AT.enable`, `tyndp_h2_import_scenario` → `tyndp_h2_imports.scenario`, `trajectories.apply_trajectories` → `trajectories.enable`. `tyndp_cross_border_flow_limits.enable`, `tyndp_lower_bounds.enable` and the new `klien_potential_limits.enable` now take effect
- All costs are in EUR2025 instead of EUR2020: technology-data v0.16.0 (was v0.14.0-2020-v2), the PyPSA-DE records of `data/pypsa-de/custom_costs_de.csv` and the AT records of `data/pypsa-at/custom_costs.csv`. All technologies use one discount rate of 7 % (decentral heating and biomass boilers had 5 %, rooftop PV and home batteries 5.5 %). Custom cost files in EUR2020 must be converted
- Imported PyPSA-DE `dfd0a3c25`. Non-sequestered HVC (plastic waste) is regional again (`sector.waste_spatial: true`), so waste CHP plants burn the waste of their own region or waste transported to it
- Merged PyPSA-Eur v2026.11.1, now the primary upstream; retained PyPSA-DE features moved to `rules/pypsa-de` and `scripts/pypsa-de`
- Merged the restructured PyPSA-DE/PyPSA-Eur workflow: one `compose_network` rule replaces `prepare_sector_network`, `add_existing_baseyear`, `add_brownfield` and `modify_prenetwork`; the `clusters`, `opts`, `sector_opts`, `ll` and `planning_horizons` wildcards are gone (only `{horizon}`), and solved networks are `networks/solved_{horizon}.nc`. AT modifications run last in `compose_network`, after the PyPSA-DE modifications. PyPSA-AT does not support perfect foresight
- `run.shared_resources.policy` is `false`: all resources are built per run
- `electricity.transmission_limit` is `vopt`; fixed `v1.xx` limits are infeasible from the second myopic horizon on after the merge
- Bumped `powerplantmatching` to 0.8.0 and the `powerplants` dataset to 0.8.1. 0.8.0 fixes the IRENASTAT download, which previously fetched a Zenodo 403 HTML page and failed in `add_existing_baseyear`; 0.8.1 is not usable as a package because it caps `pandas <3`
- Differentiation of open- and closed-loop PHS, reservoirs with and without inflows; improved Austrian hydro inflow time series
- Carbon cycle model coupling for improved biomass sector accuracy
- Optimised production paths for industry sub-sectors, replacing exogenous energy modal splits
- Updated demand profiles for industry, transport, residential, commercial, and agriculture sectors at NUTS3 resolution
- First-appearance year restrictions for technologies such as V2G, synthetic gas, and pyrolysis
- Austrian wet and solid biomass potentials from UBA and BeST
- Baseline scenario validation against Eurostat Energy Balance

### Changed
- Updated 380 kV network topology with improved resolution of electricity transmission grid for Austrian regions
- Calibrated heat sector including existing capacities per heat system, demand profiles, and building thermal retrofitting

## [Alpha]

### Added
- Austrian gas-fired power plant brownfield calibrated against the E-Control Anlagenregister, Bestandsstatistik and Betriebsstatistik ([#214](https://github.com/AGGM-AG/pypsa-at/pull/214))
- Austrian base electricity load (households, services, agriculture, rail) calibrated to the Statistik Austria NEA (NUTS2) to NUTS3 regions using Energiemosaik ([#213](https://github.com/AGGM-AG/pypsa-at/pull/213))
- Retrieval of the E-Control Anlagenregister (Strom + Gas, all Bundesländer) via the website search endpoint and NUTS3 aggregation ([#198](https://github.com/AGGM-AG/pypsa-at/pull/198))
- NUTS2 and NUTS3 administrative clustering with 1H/3H temporal resolution in the myopic workflow ([#55](https://github.com/AGGM-AG/pypsa-at/pull/55))
- National CO₂ budget constraints for Austria following KSG targets; net-zero by 2040
- Methane pyrolysis (plasma) as configurable H₂ production pathway; CH₄ split into H₂ and solid carbon black with no CO₂ emissions ([#73](https://github.com/AGGM-AG/pypsa-at/pull/73))
- enforced Open-TYNDP capacity trajectories as `p_nom_min` / `p_nom_max` bounds for EU countries (onwind, solar, solar-hsat, battery, home battery, H2 electrolysis, nuclear) ([#89](https://github.com/AGGM-AG/pypsa-at/pull/89), [#128](https://github.com/AGGM-AG/pypsa-at/pull/128))
- added solar capacity constraints based on KLIEN study ([#95](https://github.com/AGGM-AG/pypsa-at/pull/95))
- added wind capacity constraints based on KLIEN study ([#98](https://github.com/AGGM-AG/pypsa-at/pull/98))
- New statistics for `remaining_capacity` and `technical_potentials` ([#100](https://github.com/AGGM-AG/pypsa-at/pull/100))
- New `H2 for industry` bus to support industrial on-site conversion technologies; models `Methane Pyrolysis - Plasma` as on-site H2 production pathway ([#102](https://github.com/AGGM-AG/pypsa-at/pull/102))
- EAG §4(2) net-zero country level electricity balance constraint ([#104](https://github.com/AGGM-AG/pypsa-at/pull/104))
- Limit cross-country electricity flows by NTCs (TYNDP) ([#112](https://github.com/AGGM-AG/pypsa-at/pull/112))
- Added H2 imports from countries that are not in the model based on tyndp data ([#126](https://github.com/AGGM-AG/pypsa-at/pull/126))
- Added Know-How document for hydro power ([#135](https://github.com/AGGM-AG/pypsa-at/pull/135))
- Added trajectories for hydro power components ([#147](https://github.com/AGGM-AG/pypsa-at/pull/147))
- Added file list configuration for custom cost files ([#148](https://github.com/AGGM-AG/pypsa-at/pull/148))
- Added files for biogas-to-power plants from Austrian Anlagenregister ([#157](https://github.com/AGGM-AG/pypsa-at/pull/157/)) 
- Added `AT-Postal-to-NUTS3` file to map Austrian postal codes to NUTS3 region names ([#157](https://github.com/AGGM-AG/pypsa-at/pull/157/)) 
- New `loss` statistic, residual load views, and duration curve support in evals ([#161](https://github.com/AGGM-AG/pypsa-at/pull/161))
- Data retrieval and preparation for Statistik Austria Nutzenergieanalyse ([#174](https://github.com/AGGM-AG/pypsa-at/pull/174))
- Added regional industrial demand overrides from Statistik Austria NEA data ([#177](https://github.com/AGGM-AG/pypsa-at/pull/177))
- EAG limits for solar, wind, hydro and bioass added ([#179](https://github.com/AGGM-AG/pypsa-at/pull/179))
- Added Austrian regional vehicle-stock and NEA-based road transport demand data ([#188](https://github.com/AGGM-AG/pypsa-at/pull/188))
- Heat demand totals based on NEA data and spatial disaggregation based on austrian heatmap ([#182](https://github.com/AGGM-AG/pypsa-at/pull/182))
- Added Austrian onshore-wind brownfield capacity vintages based on historical generation and KLIEN potentials ([#208](https://github.com/AGGM-AG/pypsa-at/pull/208))
- Calibrated Austrian hydro fleet: powerplantmatching duplicates dropped, technology reclassification of the large river chains, operator-sourced capacity corrections and relocations, Grenzkraftwerke treaty shares, missing plants above 10 MW (Kamp, Lech, Salzach, Sill, Traun, Enns, Große Mühl, Großarl, Kleinarl, Rauris, Trisanna, Defereggen, Stubai, Ill, Lutz, Alfenz and Stubach, incl. the ÖBB railway plants and industrial self-suppliers), and the Anlagenregister *Kleinwasserkraft* fleet scaled to the E-Control Bestandsstatistik
- Major hydropower upgrade: potentials and trajectories from KLIEN study, small plants from Anlagenregister, calibration targets from yearly e-control statistics, profile stay ERA5

### Fixed
- Switzerland now follows split of biomass into un-/sustainable biomass potential [#217](https://github.com/AGGM-AG/pypsa-at/pull/217)

### Changed
- Merged PyPSA-DE main (incl. PyPSA-Eur 2026.08): pandas 3, PyPSA 1.3; ppm 0.6.1
- Blocked imports of Russian methane via Ukraine and TurkStream ([#129](https://github.com/AGGM-AG/pypsa-at/pull/129))
- modified Austrian brownfield gas grid with AGGM expert data; disabled expansion of pipelines until 2040; disabled building of new methane pipelines in the model ([#91](https://github.com/AGGM-AG/pypsa-at/pull/91))
- Updated gas storage capacities from AGSI and AT-specific data sources ([#111](https://github.com/AGGM-AG/pypsa-at/pull/111))
- Updated README features section and restructured CHANGELOG to Keep a Changelog format ([#124](https://github.com/AGGM-AG/pypsa-at/pull/124))
- Updated PHS modeling by exchanging StorageUnits with 2x Links + Bus + Store + Generator ([#131](https://github.com/AGGM-AG/pypsa-at/pull/131))
- Changed Inflow data source to PEMMDB data with ERA5 profiles ([#146](https://github.com/AGGM-AG/pypsa-at/pull/146))
- Added Austrian biogas-to-power plants from Anlagenregister as brownfield capacities ([#157](https://github.com/AGGM-AG/pypsa-at/pull/157/))
- Updated Austrian brownfield gas grid data ([#207](https://github.com/AGGM-AG/pypsa-at/pull/207))

