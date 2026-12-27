# SR-CRN paper cases — measured-area FBR-fitted reproducibility package

This directory is the supplementary case and reproducibility package for the revised Paper 4 simulations that use:

1. the **measured H2-pulse chemisorption catalyst area** (`0.1524 m2 per g of sample`), and
2. the **measured-area FBR-fitted, temperature-scaled Delgado kinetic mechanism**.

It mirrors the structure of `validation/SR-CRN paper cases` and contains every runnable case, the retained solver outputs, the chemisorption and kinetic provenance, processed result tables and the publication figures.

## Start here

| Item | Where to find it |
|---|---|
| Complete network definitions, stream connections, splitters, reactor types, areas and residence times | `inputRN.dic` and `inputCatalyticFBR.dic` in each case folder under `03 Network Resolution/` (temperature hierarchy, PBR holdout and axial controls) |
| Measured chemisorption area, uptake, dispersion and caveats | `00 Reproducibility information/01 Network definitions and catalyst allocations/` and the PDF/XLS copies of the instrument report |
| Fitted kinetic mechanism and per-reaction parameter changes | `00 Reproducibility information/02 Kinetic and thermodynamic files/` |
| Validation results, independent checks and comparison to experiment | `00 Reproducibility information/03 Solver settings and surface states/` |
| Flow-reference, space-time, velocity and kinetic-search evidence | `00 Reproducibility information/03 Solver settings and surface states/` |
| Measured-area axial exchange, series-resistance, diffusivity, bubble-resolution and splash diagnostics | `03 Network Resolution/800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/` and the `axial_*.csv` tables in `06 Publication Outputs/processed_data/` |
| Publication figures, point-level data and generating script | `06 Publication Outputs/figures/`, `06 Publication Outputs/processed_data/` and `07 Scripts/Validation and provenance/make_measured_area_figures.py` |
| Curated principal network dictionaries | `00 Reproducibility information/01 Network definitions and catalyst allocations/` |
| Standalone verification, Chemkin cross-platform cases, mechanism library and validation scripts | `01 Intenal verification/`, `02 Cross Platform/`, `05 Mechanisms/` and `07 Scripts/` |

## Directory map

The eight top-level folders have the same names as `validation/SR-CRN paper cases`. Measured-area simulations replace the former effective-area cases inside the scientific folders, while the original support folders are retained.

- `00 Reproducibility information/` - same five subfolders as the original package:
  - `01 Network definitions and catalyst allocations/` - measured chemisorption report, area basis and curated measured-area network dictionaries; the dictionary definitions are documented below.
  - `02 Kinetic and thermodynamic files/` - fitted Delgado mechanism, chemistry files, parameter-change table and build script.
  - `03 Solver settings and surface states/` - validation results and checks, flow-reference and space-time evidence, and source-Delgado/PBR-fitted comparison evidence.
  - `04 Software versions and Chemkin comparison/` - software identities and pointer to the archived Chemkin cases.
  - `05 Runtime measurements/` - measured-area single-run wall times; the timing protocol and results are documented below.
- `01 Intenal verification/` - standalone sPSR/sPFR, zero-area, zero-residence-time, limiting-behaviour, phase-consistency and coupled-network verification inputs (original folder spelling retained).
- `02 Cross Platform/` - matched Delgado NetSMOKE++ and ANSYS Chemkin dilute and reacting cPSR/cPFR inputs, outputs and comparison summaries.
- `03 Network Resolution/` - measured-area temperature hierarchy:
  - `600 C/` and `700 C/` each have `01 Model hierarchy at 0.1 m per s/` and `02 Model hierarchy at 0.2 m per s/`, with the single cPSR, single cPFR, series, hand-built bubble-emulsion and generated network cases as available.
  - `800 C/01 Reactor and network hierarchy/` - the five measured-area reactor levels at both velocities.
  - `800 C/02 Velocity and area studies/05 PBR holdout measured area/` - three packed-bed cPFR holdout cases at the measured area and three flow-reference conventions.
  - `800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/` - eighteen measured-area axial cases, processing scripts and manifest. The two remaining 800 C subfolders, `04 Mechanism studies/` and `05 Reproductions and legacy copies/`, are layout placeholders described below.
- `04 Effect of kinetics/` - the original five mechanism headings `Appari/`, `Choi/`, `Dehimi/`, `Delgado/` and `Janardhanan/`; each contains its measured-area cases at 600, 700 and 800 C. `Dehimi/` separates `Bar pressure basis/` and `Atmosphere pressure basis/`; `Delgado/` separates `FBR-fitted/` and `Source parameters/`.
- `05 Mechanisms/` - the mechanism library (kinetic, thermodynamic and transport files) with the same eight mechanism folders as the original package.
- `06 Publication Outputs/` - only the original two subfolders: `figures/` with PNG/SVG outputs and `processed_data/` with point-level CSVs.
- `07 Scripts/` - `Generator reference source/` and `Validation and provenance/`; the latter also contains `make_measured_area_figures.py`. The axial-diagnostic processing scripts remain beside their cases in the axial-diagnostics folder.

The original package's effective-area values in `00 Reproducibility information` and its former `03 Network Resolution`/`04 Effect of kinetics` cases are superseded by the measured-area cases and provenance in these same-role folders. No old effective-area diagnostic is used as current evidence.

## Principal measured-area network definitions

The folder `00 Reproducibility information/01 Network definitions and catalyst allocations/` combines the measured chemisorption area basis with the curated measured-area network definitions, replacing the original effective-area allocation set.

The measured H2-pulse area is 0.1524 m2 per g of sample. For 486 g of FBR catalyst the area is 74.0664 m2, and for 7 g of packed-bed catalyst it is 1.0668 m2. The instrument PDF/XLS files, pulses, summary and area comparisons are in this folder.

| Curated dictionary | Source case | Key allocation |
|---|---|---|
| `FBR single cPSR 800 C 0.10 m per s - inputRN.dic` | `03 Network Resolution/800 C/01 Reactor and network hierarchy/0.1 m per s/01 Single cPSR` | R1 catalytic PSR, 74.0664 m2, residence time 1.0 s |
| `FBR retained generated network 800 C 0.20 m per s - inputRN.dic` | `03 Network Resolution/800 C/01 Reactor and network hierarchy/0.2 m per s/05 Generated network` | Retained common-emulsion generated case: R1 emulsion PSR 70.36308 m2, tau 1.0 s; five catalyst-free bubble gas PFRs; splash PSR 3.70332 m2, tau 0.1 s; total 74.0664 m2 |
| `FBR axial-cells diagnostic 800 C 0.20 m per s - inputRN.dic` | `03 Network Resolution/800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/cases/axial_baseline` | Five paired local cells, each catalytic emulsion PSR 14.072616 m2, total emulsion 70.36308 m2; splash 3.70332 m2; local series Kbe 24.6762, 10.3509, 6.5509, 6.2971 and 6.2971 s-1 |
| `PBR cPFR holdout 800 C reference 0 C - inputRN.dic` | `03 Network Resolution/800 C/02 Velocity and area studies/05 PBR holdout measured area/01 cPFR flow reference 0 C` | Catalytic PFR at measured packed-bed area 1.0668 m2, diameter 0.006 m, length 0.20 m |

The retained common-emulsion generated case in `03 Network Resolution/800 C/01 Reactor and network hierarchy/0.2 m per s/05 Generated network` stores the expanded dictionary that produced 22.102% CH4 and 33.720% CO2 at 800 C and 0.20 m/s. The axial diagnostic cases are separate measured-area calculations with the corrected Kunii-Levenspiel series closure and local reacting cells; they are not the source of the retained 22.102% value.

## Measured-area axial diagnostics

The folder `03 Network Resolution/800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/` contains the replacement diagnostics for the revised manuscript. Eighteen raw cases are retained there: thirteen exchange, closure, splash and resolution controls, plus five minimum-fluidisation velocity sensitivity cases. Every case uses the FBR-fitted Delgado candidate in `00 Reproducibility information/02 Kinetic and thermodynamic files`, the measured H2-pulse area of 74.0664 m2 for 0.486 kg of catalyst, and the former FBR reference condition (800 C, 1 atm, 0.20 m s-1 superficial velocity, 0.10 m s-1 minimum-fluidisation velocity, 0.20 m bed height, 50.8 mm bed diameter, both voidages 0.50). The cases use the current generator's **AxialCells** model: paired bubble PFR and reacting emulsion cPSR at each height cell, local bubble-emulsion exchange, no axial dispersion, and 5% of the catalyst in the splash zone unless stated otherwise.

The solver was `projects/VS/x64/Release/NetSMOKEpp.exe`, 7,611,904 bytes, SHA-256 `2136AAC8AB7F2C3183A18716465FCDFEBF2604275BF60A31370D6E75089C9020`. Each case was run in its own directory and exited with code 0. The mass-flow closure residual is within 2 x 10-5 relative in every case. Raw `output/StreamSummary.out`, `run.log`, `inputRN.dic`, `inputCatalyticFBR.dic`, chemistry, generated kinetics and, where emitted by the generator, `fluidization_exchange.csv` are retained in `cases/`.

In the rest of this section, `cases/` and `scripts/` refer to subfolders of `03 Network Resolution/800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/`.

### Cases

- `cases/axial_baseline`: nominal `KbeFactor = 1`, `BubbleNumber = 5`, `SplashCatalystFraction = 0.05`, default mixture-averaged molecular diffusivity.
- `cases/axial_kbe0`, `axial_kbe0p1`, `axial_kbe0p5`, `axial_kbe2`: generator `@KbeFactor` controls on the series exchange coefficient.
- `cases/axial_kbc_only`: the generated nominal network is used with each exchanger `Kbe` replaced by the corresponding bubble-cloud coefficient `Kbc` at the same diffusivity and transfer volume. This is the single-resistance comparison; its retained input is the consumed input. `inputCatalyticFBR.nominal_recipe.txt` is the recipe that generated it before the manual `Kbe` substitution, `run_nominal_generation.log` records that generation, and `fluidization_exchange.generated_nominal.csv` records the nominal coefficients from which `Kbc` was read.
- `cases/axial_kinematic`: `@InterphaseDiffusivityModel KinematicViscosity`, a comparison-only diffusivity proxy; the series resistance remains active.
- `cases/axial_splash0`: `@SplashCatalystFraction 0`.
- `cases/axial_nb1`, `axial_nb3`, `axial_nb9`, `axial_nb15`, `axial_nb20`: bubble-number/height-resolution controls; the nominal five-cell case is `axial_baseline`.
- `cases/umf_0p07`, `umf_0p08`, `umf_0p09`, `umf_0p095`, `umf_0p10`: `@MinimumFluidizationVelocity` sensitivity at fixed measured area 74.0664 m2, fixed FBR-fitted kinetics and `u0 = 0.20 m s-1`. These are the measured-area replacements for the earlier effective-area refit sweep.

### Processed results and figure

`scripts/build_axial_diagnostics.py` reads the retained raw cases and writes:

- `06 Publication Outputs/processed_data/axial_profile_cells.csv`: five cell midpoints with bubble diameter, rise velocity, `Kbc`, `Kce`, series `Kbe`, transfer volume and representative bubble fraction; net CH4, CO2, H2, CO, H2O and N2 transfer is calculated as bubble-inlet molar flow minus bubble-outlet molar flow across each exchanger. Positive values are transfer from bubble to emulsion.
- `06 Publication Outputs/processed_data/axial_exchange_strength.csv`: conversions for `KbeFactor` 0, 0.1, 0.5, 1 and 2.
- `06 Publication Outputs/processed_data/axial_closure_controls.csv`: series, single-resistance and kinematic-proxy controls with capacity sums and conversion differences.
- `06 Publication Outputs/processed_data/axial_mesh_resolution.csv`: one to twenty bubble cells.
- `06 Publication Outputs/processed_data/axial_splash_sensitivity.csv`: 5% versus zero splash catalyst.
- `06 Publication Outputs/processed_data/axial_umf_sensitivity.csv`: `umf` 0.07-0.10 m s-1 at fixed measured area and fitted kinetics.

`scripts/make_axial_exchange_figure.py` reads the cell table and writes `06 Publication Outputs/figures/Figure_S14_axial_exchange_measured_area.png` and `.svg` in the Paper 4 house style (Times New Roman 12, bold panel headings). The supplementary figure plots bubble diameter, the representative bubble holdup and net CH4, CO2 and H2 interchange at the five cell midpoints.

### Headline values (from the processed tables)

| Quantity | Value |
|---|---:|
| Nominal axial CH4 / CO2 conversion | 35.1495% / 51.3550% |
| Nominal axial H2/CO | 0.62533 |
| Representative bubble fraction | 0.261298 |
| Bubble diameter, cell 1 to cap | 10.311 to 30.480 mm (cap reached at cell 4) |
| Series `Kbe`, cell 1 to cell 5 | 24.676 to 6.297 s-1 |
| CH4 transfer to emulsion, cell 1 to cell 5 | 24.752 to 11.824 umol s-1 |
| H2 transfer to emulsion, cell 1 to cell 5 | -21.777 to -18.760 umol s-1 (net transfer into bubbles) |
| Series / `Kbc`-only exchange capacity | 0.26719 (26.72%) |
| Series minus `Kbc`-only CH4 / CO2 | -1.0616 / -1.2793 percentage points |
| Kinematic proxy minus mixture-averaged molecular CH4 / CO2 | -0.1713 / -0.2239 percentage points |
| Removing splash minus nominal CH4 / CO2 | -0.2889 / -0.5040 percentage points |
| Minimum-fluidisation sweep, `umf = 0.07-0.10 m s-1` | CH4 34.291-35.149%; CO2 50.325-51.355% at the fixed measured area and fitted kinetics; no area refit |

The original comparison texts and figures used the former effective-area calibration. Those historical values are not retained as current diagnostics; this folder and the processed tables above replace them.

## Area basis (measured chemisorption)

Source: `validation/Chemisorption/20261223-Ni-FCC-H2-Pulse.XLS` and `.PDF`; summary in `00 Reproducibility information/01 Network definitions and catalyst allocations/chemisorption_summary.csv`.

The AutoChem III H2-pulse report gives:

| Quantity | Value |
|---|---:|
| Sample mass | 0.0484 g |
| Assumed Ni loading | 3.040 wt% |
| Assumed reduction | 100.00% |
| Stoichiometry factor used by instrument | 1.000 (instrument substituted for unspecified H2/Ni factor) |
| Cumulative H2 uptake | 3.900 × 10⁻³ mmol g⁻¹ |
| Metal dispersion | 0.7533% |
| Metallic surface area | 0.1524 m² per g of sample |
| Metallic surface area | 5.0146 m² per g of metal |
| Equivalent crystallite size | 134.41 nm hemisphere; 112.01 nm cube |
| FBR area for 486 g | 0.1524 × 486 = **74.0664 m²** |
| PBR area for 7 g | 0.1524 × 7 = **1.0668 m²** |
| Factor-2 stoichiometry sensitivity | **148.1328 m²** for 486 g |

Caveats retained in the package: no calibration standard is reported; the measurement is from a single 0.0484 g sample; the assumed 3.04 wt% loading enters dispersion and per-gram-metal area, not the per-gram-sample uptake area; a H2 pulse at about 500 °C and an equivalent crystallite size much larger than the 24.5 ± 7.1 nm microscopy mean mean the sample may not represent the fresh catalyst. The factor-2 convention is reported separately and not silently adopted.

## Fitted kinetic mechanism

Source: `00 Reproducibility information/02 Kinetic and thermodynamic files/CANDIDATE.json` and `parameter_changes.csv`. Base: reconciled Delgado (2015) chemistry, 52 surface reactions, 14 site species.

The fitted modification is applied at the fixed measured area:

- common effective temperature scaling on all 52 reaction lines:
  `s(T) = s800 exp[−ΔE/R (1/T − 1/Tref)]`, with `Tref = 1073 K`, `s800 = 0.0226620666`, `ΔE = 314,998 J mol⁻¹`;
- CO2(s) desorption multiplier `f_CO2des = 1.033470` on `CO2(s) => CO2 + NI(s)`;
- H2O(s) desorption factor `f_H2O(T) = f_H2O,ref exp[−ΔE_H2O/R (1/T − 1/Tref)]`, with `f_H2O,ref = 0.753436`, `ΔE_H2O = 125,991 J mol⁻¹`, on `H2O(s) => H2O + NI(s)`.

The common factor is 6.95558 × 10⁻⁶ at 600 °C, 6.01643 × 10⁻⁴ at 700 °C and 2.26621 × 10⁻² at 800 °C. Applying the same multiplier to forward and reverse directions preserves equilibrium constants. The magnitudes are empirical calibration values for the Yu Ni/FCC data, not published elementary barriers. The literature basis is Delgado et al. (2015) §§5.1–5.4 and `docs/kineticsReport.md`.

## Fluidised-bed calibration and velocity validation

Source: `06 Publication Outputs/processed_data/fbr_fit_comparison_to_yu.csv` and `validation_results.csv`; raw outputs in each case's `output/StreamSummary.out`. Temperatures are reported in °C (the simulator set-points 873, 973 and 1073 K correspond to 599.85, 699.85 and 799.85 °C, labelled 600, 700 and 800 °C).

| Reactor | T (°C) | u (m s⁻¹) | Model CH4 / CO2 (%) | Model H2/CO | Yu CH4 / CO2 (%) | Yu H2/CO |
|---|---:|---:|---:|---:|---:|---:|
| Single cPSR | 600 | 0.1 | 0.079 / 0.161 | 0.317 | nil | not reported |
| Single cPSR | 700 | 0.1 | 3.214 / 5.913 | 0.408 | 2.810 / 6.131 | 0.41 |
| Single cPSR | 800 | 0.1 | 41.493 / 56.759 | 0.689 | 41.898 / 56.460 | 0.67 |
| Generated network | 600 | 0.2 | 0.040 / 0.082 | 0.312 | nil | not reported |
| Generated network | 700 | 0.2 | 1.652 / 3.166 | 0.372 | 1.763 / 2.518 | 0.37 |
| Generated network | 800 | 0.2 | 22.102 / 33.720 | 0.584 | 21.151 / 32.986 | 0.71 |

The largest absolute conversion errors are 0.951 percentage points CH4 and 0.734 percentage points CO2. The 0.1 m s⁻¹ single-cPSR results at 600, 700 and 800 °C were the calibration targets; the 0.2 m s⁻¹ generated-network results are a transferred velocity holdout.

## Packed-bed holdout

Source: `06 Publication Outputs/processed_data/pbr_holdout_predictions.csv`; cases in `03 Network Resolution/800 C/02 Velocity and area studies/05 PBR holdout measured area/`.

| Flow reference | T (°C) | Model CH4 / CO2 (%) | Model H2/CO | Yu approximate |
|---|---:|---:|---:|---|
| 0 °C | 800 | 53.688 / 67.949 | 0.766 | ~97 / ~97%, ~0.96 |
| 25 °C | 800 | 55.961 / 69.742 | 0.781 | ~97 / ~97%, ~0.96 |
| 800 °C | 800 | 87.813 / 92.267 | 0.952 | ~97 / ~97%, ~0.96 |

All eight primary validation runs pass the numerical/physical validator (8/8 PASS, 115/115 independent checks). The packed-bed holdout failure is a model–data mismatch, not a solver failure. The flow-reference / space-time check (`space_time_velocity_check.csv`) shows PBR superficial velocity 0.1158 or 0.1061 m s⁻¹ versus 0.1000 m s⁻¹ for the FBR 0.1 m s⁻¹ case, and empty-bed space time 1.727 or 1.885 s versus 2.000 s. Conversely, Delgado at its source parameters fitted to the packed bed predicts FBR CH4 conversions of 53.585–93.426% (errors 32.395–79.854 percentage points CH4); see `00 Reproducibility information/03 Solver settings and surface states/`.

## Publication figures

Generated by `07 Scripts/Validation and provenance/make_measured_area_figures.py` from the CSV files in `06 Publication Outputs/processed_data/`. The supplementary axial profile is generated by `scripts/make_axial_exchange_figure.py` beside the axial diagnostic cases. Each figure is supplied as PNG and SVG. The house style follows the predecessor scripts: Times New Roman serif text at 12 pt throughout (including chemical subscripts and unit superscripts in mathtext), the Okabe-Ito blue/orange/green palette, white background and y-only light grid. Subplot headings are bold. Figures 8 and 10 have hairline borders on all four sides of every panel; the other figures keep the predecessor y-only axis style. Every SVG text element retains the Times New Roman 12 declaration (`font-size: 12px; font-family: 'Times New Roman'`); automatic mathtext sub/superscripts use the scaled derivative required for typographic subscripts. In the Word documents the figures are embedded as SVG pictures with the PNG as a fallback.

| Figure | File | Source data | Content |
|---|---|---|---|
| Figure 8 | `Figure_8_reactor_hierarchy_800C_FBRfit.png/.svg` | `hierarchy_temperature_FBRfit.csv` | Temperature-resolved reactor hierarchy at 600, 700 and 800 C and 74.0664 m2 with FBR-fitted Delgado kinetics, six panels: 0.1 and 0.2 m s^-1 at each temperature. Bars: CH4/CO2 conversion (0-100%) and H2/CO on the right axis; dashed/dotted lines: preheated Yu targets where reported. Non-converged single-cPFR cases at 600 C and single-cPSR at 800 C/0.2 m s^-1 are marked and left blank. |
| Figure 9 | `Figure_9_FBR_temperature_velocity_response.png/.svg` | `fbr_fit_source_yu_comparison.csv` | CH4 and CO2 conversion versus temperature for model lines and preheated Yu points at both velocities. |
| Figure 10 | `Figure_10_mechanism_comparison_800C_measured_area.png/.svg` | `mechanism_comparison_temperature_measured_area.csv` | Temperature-resolved mechanism comparison at 74.0664 m2 and 600-800 C, six panels (0.1 m s^-1 cPSR; 0.2 m s^-1 generated network). Seven series: Delgado FBR-fitted, Delgado source, Dehimi bar, Dehimi atm, Janardhanan, Choi and Appari. The missing Choi 600 C network bar is marked as non-converged. |
| Figure 11 | `Figure_11_surface_states_800C_measured_area.png/.svg` | `surface_fractions_temperature_measured_area.csv` | Temperature-resolved terminal site fractions on the 0.1 m s^-1 single cPSR at 74.0664 m2: 600, 700 and 800 C rows for Delgado FBR-fitted, Dehimi bar, Janardhanan, Appari and Choi. Each panel shows the eight largest site fractions on a symlog axis; per-panel other-species and all-species text annotations are omitted. |
| Figure 12 | `Figure_12_validation_cost_error.png/.svg` | `validation_cost_error_measured_area.csv` | (a) Single-run solver wall time for the six FBR runs and two ambient-reference PBR holdouts; (b) CH4/CO2 mean absolute error against preheated Yu data versus wall time. PBR holdout MAE exceeds the plotted range (36.18 and 34.15 percentage points). |
| Figure 13 | `Figure_13_600C_simulations.png/.svg` | `fbr_fit_source_yu_comparison.csv` | 600 ?C simulations: FBR-fitted versus reported nil conversion; source versus fitted kinetics; H2/CO. |
| Figure 14 | `Figure_14_700C_simulations.png/.svg` | `fbr_fit_source_yu_comparison.csv` | 700 ?C simulations: FBR-fitted versus Yu conversion; source versus fitted kinetics; H2/CO. |
| Figure S6 | `Figure_S6_FBR_measured_area_calibration.png/.svg` | `fbr_fit_source_yu_comparison.csv` | Calibration view of conversion and H2/CO at 600, 700 and 800 °C, 0.1 and 0.2 m s⁻¹, FBR-fitted model versus preheated Yu data. |
| Figure S14 | `Figure_S14_axial_exchange_measured_area.png/.svg` | `axial_profile_cells.csv` | Measured-area axial diagnostic at 800 °C and 0.20 m s⁻¹: bubble diameter, representative bubble holdup and net CH₄/CO₂/H₂ interchange at the five cell midpoints. Positive interchange is bubble to emulsion. |

The Word manuscript embeds the revised temperature-resolved Figures 8, 10 and 11 as SVG with PNG fallback. The Supplementary Information embeds S6 and the measured-area versions of Figures 8–14 as Figures S6–S13, and the new measured-area axial exchange profile as Figure S14. The condensed response refers to these figures and does not duplicate manuscript figures or exhibits. No earlier fitted-area diagnostic is used as current evidence in the revised documents or in this package.

## Software identity and validation

- Original measured-area campaign executable: NetSMOKE++ 2.0, Windows x64 Release built with Intel oneAPI 2026, pinned executable `D02AB35134481AA4FC9D57F2C2F93F97A9B6DF2A8728486483386F6F27B9E7D5`, 7,577,600 bytes.
- Temperature-resolved extension executable (40 new runs in directories 06 and 07): `C:\Users\Administrator\NetSMOKE\projects\VS\x64\Release\NetSMOKEpp.exe`, 7,611,904 bytes, modified 2026-11-17 22:53:08, SHA-256 `2136AAC8AB7F2C3183A18716465FCDFEBF2604275BF60A31370D6E75089C9020`. Both the 40 temperature-resolved extension cases and the 18 measured-area axial diagnostics used this later build. The same in-process CHEMKIN preprocessor regenerated each case's kinetics.
- FBR and PBR validation campaign: `validation/paper4/07_reports/kinetic_fit_measured_area_20261223/validation_campaign_20261223_204207/`.
- Chemisorption analysis: `validation/paper4/07_reports/chemisorption_impact_20261223/`.
- PBR-fitted comparison: `validation/paper4/07_reports/kinetic_fit_pbr_20261223/`.
- ANSYS Chemkin 2026 R1 (v261) was used for the reacting cPSR/cPFR comparison. The exact inputs, interpreted mechanisms, outputs and comparison summaries are in `02 Cross Platform/`. Commercial Chemkin executables are not redistributed.

## Runtime measurement protocol and results

`00 Reproducibility information/05 Runtime measurements/Measured-area validation wall times.csv` is the measured-area timing table, also retained as `validation_cost_error_measured_area.csv` in `06 Publication Outputs/processed_data/`.

The eight validation runs took 0.668-1.077 s per solver process on the campaign workstation: Intel Core i9-14900HX, 31.7 GiB RAM, Windows 11 x64. The six FBR runs took 0.692-1.069 s and the two ambient-reference PBR holdout runs took 0.668 and 1.077 s. Each value is the external elapsed time of one solver process from start to exit, including startup, in-process CHEMKIN preprocessing when active, reading the network, solving and writing output. It excludes post-processing, independent validation, plotting and archival sealing. These are single-run observations, not a replicated performance benchmark.

## Scripts and implementation source

### Validation and provenance

`07 Scripts/Validation and provenance/Original validation modules/` contains the unmodified Python modules used by the final sealed-campaign validator:

- `paper4_core.py` parses `StreamSummary.out`, mechanism XML and elemental fluxes. It must keep this module name because `validator_final.py` imports it.
- `validator_final.py` implements the independent per-case output and site-balance checks.
- `validate_fleet.py` runs the validator over the sealed ledger and writes per-check and per-case verdicts.

These are the original module names required for Python imports. The acceptance criteria and continuation handling are documented with the validation evidence under `00 Reproducibility information/03 Solver settings and surface states/`. To rerun, place the three modules in one directory with the ledger, manifest and sealed attempts, and invoke `python validate_fleet.py --help`. The original paths and defaults are documented in the module docstrings.

### Generator reference source

`07 Scripts/Generator reference source/` contains copies of the C++ headers relevant to network construction:

- `Fluidized bed network generator.hpp` from `src/inputgenerator/InputGenerator.hpp` implements high-level catalytic fluidised-bed input generation and expanded SR-CRN construction.
- `Fluidization correlations.h` from `src/fluidization_correlations.h` implements minimum-fluidisation, bed expansion, bubble diameter and rise velocity, interchange and residence-time correlations.
- `Bubble-emulsion exchange.h` from `src/bubble_emulsion_exchange.h` implements conservative bubble-emulsion exchange.

These copies allow the high-level-to-expanded network conversion, hydrodynamic correlations and conservative exchange equations to be inspected without access to the full development tree. The repository `https://github.com/AhmadAbiso/netsmoke` at tag `v3.1` contains the complete solver source. The archived executable identities and case inputs, rather than a rebuilt copy of these headers, define the reported calculations; the executables are identified by size and SHA-256 above in this guide.

## Mechanism studies and superseded folders

The measured-area mechanism comparison is organised under `04 Effect of kinetics/` by mechanism name: Appari, Choi, Dehimi (bar and atmosphere pressure bases), Delgado (FBR-fitted and source parameters) and Janardhanan. Each contains the measured-area cases at 600, 700 and 800 C where available. The placeholder folder `03 Network Resolution/800 C/04 Mechanism studies/` is retained to match the original package layout and contains no separate duplicate cases.

The former effective-area reproduction copies are superseded by the measured-area cases in `03 Network Resolution/` and `04 Effect of kinetics/`. They were deliberately omitted from this measured-area package. The placeholder folder `03 Network Resolution/800 C/05 Reproductions and legacy copies/` is retained only to match the original package layout.

## How to run a case

Run `NetSMOKEpp.exe` from a writable copy of the case directory with that directory as working directory. The solver reads `inputRN.dic`; generated FBR cases also retain `inputCatalyticFBR.dic`, which the generator expands. The in-process CHEMKIN pre-processor regenerates `kinetics/` from `chemistry/`. Do not edit files in this package in place; copy a case first.

## Data provenance

Every number in this guide and in the figures is read from on-disk files in this package or its cited source folders. Original-campaign processed tables retain their original filenames; the temperature-resolved revisions are `hierarchy_temperature_FBRfit.csv`, `mechanism_comparison_temperature_measured_area.csv` and `surface_fractions_temperature_measured_area.csv`, each traceable to a case folder in the `case_folder` column and to `Case manifest.csv`. The new runs used nominal set-points 873 and 973 K (labelled 600 and 700 C); actual stream temperatures are stored in the processed tables and raw `output/StreamSummary.out` files. No value is estimated. Missing bars for non-converged cases are excluded rather than filled. The `axial_*.csv` tables are recomputed from the retained raw cases in `03 Network Resolution/800 C/03 Baseline generated-network checks/Axial exchange and discretisation diagnostics measured area/cases` by `scripts/build_axial_diagnostics.py` beside the axial cases; positive species transfer is bubble-to-emulsion molar flow difference across each exchanger. The original local validation workspace was `validation/paper4/`; this package is the curated measured-area campaign, its 2026-12-24 temperature extension and the new measured-area axial diagnostics.
