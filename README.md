# StarTech.com 8-Outlet 1U Horizontal Rackmount PDU (`RKPW081915` / `B0035PS5AE`) — STEP AP214 CAD Model

Parametric 3D CAD assembly and **STEP AP214 (`ISO 10303-214 / AUTOMOTIVE_DESIGN`)** release for the **StarTech.com RKPW081915** 8-Outlet 1U 19-Inch Horizontal Rackmount PDU (`120V / 15A`, `12A UL`, `1800J` Surge Protection, `6 ft` integrated NEMA 5-15P cord, TAA compliant), built to official StarTech.com datasheet dimensions with exact **EIA-310-D 1U 19-inch** rackmount ear alignment for direct mating into standard 19-inch server racks (including the companion `VEVOR 22U` network cabinet).

![StarTech RKPW081915 4-View Verification](renders/StarTech_RKPW081915_4View_Verification.png)

![StarTech RKPW081915 Open-Lid Internal Layout](renders/StarTech_RKPW081915_Internal_Layout.png)

## Release STEP AP214 File

The release **STEP AP214** multi-body colored assembly is stored in `cad/` and attached to GitHub Releases:

- [`cad/StarTech_RKPW081915_1U_PDU_AP214.step`](cad/StarTech_RKPW081915_1U_PDU_AP214.step) — `64` valid B-Rep solids (`0` invalid), verified zero internal/external B-Rep interference (`0.0000 mm³` across all 16 pairwise checks).

## Controlled Dimensions (StarTech.com `RKPW081915` Datasheet + EIA-310-D 1U)

| Feature | Metric (mm) | Imperial (in) | Coordinates / Notes |
| --- | --- | --- | --- |
| Overall Width w/ Integral 19" Ears (`X`) | `482.60 mm` | `19.000 in` | `X ∈ [-241.30, +241.30]` (`1.50 mm` black powder-coated steel) |
| Chassis Body Width (`X`) | `438.00 mm` | `17.244 in` | `X ∈ [-219.00, +219.00]` (clears `450.85 mm` 19" rail opening by `6.425 mm`/side) |
| Chassis 1U Metal Height (`Z`) | `42.70 mm` | `1.681 in` | `Z ∈ [0.00, +42.70]` (clears `44.45 mm` 1U rack pitch by `0.875 mm` top & bottom) |
| Chassis Metal Depth (`Y`) | `95.50 mm` | `3.760 in` | `Y ∈ [-1.50, +94.00]` (`94.00 mm` behind `Y = 0` rack-rail mating face) |
| Depth w/ Rear NEMA 5-15R Outlets | `97.90 mm` | `3.854 in` | `Y ∈ [-1.50, +96.40]` (`2.40 mm` outlet face projection) |
| Depth w/ Fixed Strain-Relief Bushing | `117.50 mm` | `4.626 in` | `Y ∈ [-1.50, +116.00]` (Heyco ribbed bushing at `X = +198.00 mm`) |
| Front Breaker Switch Protrusion (`-Y`) | `5.20 mm` | `0.205 in` | Rocker tip at `Y = -6.70 mm` (`-5.20 mm` past front face; clears `58 mm` VEVOR door by `51.30 mm`) |
| **EIA-310-D Horizontal Slot Pitch** | **`465.125 mm`** | **`18.312 in`** | `4×` obround slots (`10.50 × 6.80 mm`, M5 / M6 / `#10-32`) at `X = ±232.5625 mm` |
| **EIA-310-D 1U Vertical Slot Pitch** | **`31.750 mm`** | **`1.250 in`** | Symmetric at `Z = +5.475 mm` & `+37.225 mm` (aligns to 1U Hole 1 & Hole 3) |
| Front Controls & Indicators | `15A Breaker` + `2× LED` | `120V / 15A` | Left `SURGE` (amber, `X = -152`) & `GROUND` (green, `X = -132`) LEDs; Right illuminated red `RESET/OFF` breaker (`X = +194`) |
| Rear AC Receptacles | `8× NEMA 5-15R` | `120V / 15A (12A UL)` | `4` duplex pairs at `40.00 mm` pitch (`X = +162` to `-118 mm`), horizontal blade slots + D-ground hole |
| Integrated Input Power Cord | `6.0 ft (1.8 m)` | `14 AWG / 3C SJT` | Modeled as fixed strain-relief bushing + suppressible `R = 38 mm` cord routing stub & NEMA 5-15P plug |

## Coordinate System & Direct 19-Inch Rack Mating (Creo Parametric)

- **`X = 0.00`**: Chassis & 19-inch rack centerline (`-X` front-left, `+X` front-right)
- **`Y = 0.00`**: Rear mating face of the integral 1U 19-inch rackmount ears (mate directly to `FRONT_RAIL_FACE_Y`, e.g., `Y = -222.00 mm` on the VEVOR 22U cabinet, or `REAR_RAIL_FACE_Y` for rear-post mounting)
- **`Z = 0.00`**: Underside of the `42.70 mm` steel chassis (mate at `Z_U_bottom + 0.875 mm` within a `44.45 mm` 1U bay for exact `6.350 / 38.100 mm` EIA-310-D rail-hole centering)

### VEVOR 22U Network Cabinet (`SPT-604-22`) Fit Verification

- **Rail opening clearance**: `438.00 mm` body `< 450.85 mm` opening (`6.425 mm`/side clearance)
- **Front door clearance**: `6.70 mm` breaker rocker projection behind `Y = 0` `< 58.00 mm` front glass door gap (`51.30 mm` clearance)
- **Short-depth rack compatibility**: `94.00 mm` body (`116.00 mm` incl. fixed strain-relief bushing) fits easily in any 4"+ deep rack and leaves `> 340 mm` of rear cable routing clearance inside the `457.20 mm` VEVOR 22U rail span

## STEP AP214 Assembly Structure

Import `cad/StarTech_RKPW081915_1U_PDU_AP214.step` as an **Assembly** in Creo Parametric / SolidWorks / Fusion / FreeCAD to preserve the 5 sub-assemblies and AP214 colors (`64` valid B-Rep solids):

- `STARTECH_RKPW081915_1U_PDU_ASSY`
  - `CHASSIS_ENCLOSURE_1U` — Integral `1.50 mm` front faceplate & 19" EIA-310-D ears, folded lower U-channel housing w/ internal screw flanges, removable top cover, and `10×` M3 Phillips pan-head fasteners (`6×` top cover + `4×` rear duplex screws)
  - `FRONT_CONTROLS_AND_LEDS` — Front-right `15A` illuminated breaker bezel/housing + ruby-red `RESET/OFF` rocker actuator, `2×` LED bezels, amber `SURGE` LED & green `GROUND` LED
  - `REAR_OUTLETS_AND_STRAIN_RELIEF` — `8×` authentic NEMA 5-15R receptacles (recessed neutral/hot horizontal slots & D-ground holes) + fixed Heyco-style ribbed strain-relief bushing
  - `INTERNAL_BUSBARS_AND_SURGE_PCB` — `3×` solid copper power distribution busbars w/ outlet tap tabs + `1800J` FR4 surge-protection PCB w/ `3×` blue MOV varistor discs & X2 EMI film capacitor
  - `POWER_CORD_STUB_SUPPRESSIBLE` — Heavy-duty `14 AWG SJT` cord routing stub (`R = 38 mm` analytic bend) & molded NEMA 5-15P plug w/ brass prongs *(suppress in top-level rack assemblies if using custom cable harnesses)*

## Regenerating Locally

```powershell
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe cadquery pillow vtk
.venv\Scripts\python.exe build_startech_rkpw081915.py
.venv\Scripts\python.exe verify_and_render.py
```

## Files

- `cad/StarTech_RKPW081915_1U_PDU_AP214.step` — Release **STEP AP214** multi-body assembly (also attached to GitHub Releases)
- `build_startech_rkpw081915.py` — Parametric CadQuery source script
- `verify_and_render.py` — Round-trip STEP AP214 validator, B-Rep zero-interference auditor, and VTK 4-view + open-lid renderer
- `renders/StarTech_RKPW081915_4View_Verification.png` — 4-view shaded exterior verification render
- `renders/StarTech_RKPW081915_Internal_Layout.png` — Open-lid internal architecture & clearance audit render
