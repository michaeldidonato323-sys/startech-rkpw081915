"""
Round-trip STEP AP214 verification, dimensional & B-Rep zero-interference audit,
and multi-view shaded VTK rendering for:
  - StarTech_RKPW081915_1U_PDU_AP214.step
"""

from __future__ import annotations

from pathlib import Path
import cadquery as cq
import vtk
from PIL import Image, ImageDraw, ImageFont

from build_startech_rkpw081915 import (
    BODY_REAR_Y,
    BODY_W,
    CHASSIS_H,
    CHASSIS_TOTAL_D,
    EIA_PITCH_X,
    EIA_PITCH_Z,
    FRONT_FACE_Y,
    OUTLET_PROJ_Y,
    RACK_TOTAL_W,
    STRAIN_RELIEF_LEN,
    build_pdu_assembly,
)


def verify_step(step_path: Path, min_solids: int = 20) -> tuple[int, float, cq.BoundBox]:
    print(f"=== Round-Trip STEP AP214 Verification: {step_path.name} ===")
    assert step_path.exists(), f"STEP file missing: {step_path}"
    size_kb = step_path.stat().st_size / 1024.0
    print(f"  File size       : {size_kb:.1f} KB ({size_kb / 1024.0:.2f} MB)")

    header = step_path.read_text(encoding="utf-8", errors="ignore")[:4000]
    assert "AUTOMOTIVE_DESIGN" in header, f"{step_path.name} is not AP214 (AUTOMOTIVE_DESIGN)!"
    print("  STEP schema     : ISO 10303-214 (AUTOMOTIVE_DESIGN)")

    imported = cq.importers.importStep(str(step_path))
    solids = imported.solids().vals()
    invalid = [i for i, s in enumerate(solids) if not s.isValid()]
    total_vol = sum(s.Volume() for s in solids)
    bb = imported.val().BoundingBox()

    print(f"  B-Rep solids    : {len(solids)} (invalid: {len(invalid)})")
    print(f"  Total volume    : {total_vol:.1f} mm^3 ({total_vol / 1000.0:.2f} cm^3)")
    print(
        f"  Envelope (mm)   : X=[{bb.xmin:.2f}, {bb.xmax:.2f}] ({bb.xlen:.2f})  "
        f"Y=[{bb.ymin:.2f}, {bb.ymax:.2f}] ({bb.ylen:.2f})  "
        f"Z=[{bb.zmin:.2f}, {bb.zmax:.2f}] ({bb.zlen:.2f})"
    )

    assert len(solids) >= min_solids, f"Expected >= {min_solids} solids, got {len(solids)}"
    assert len(invalid) == 0, f"Invalid B-Rep solids found: {invalid}"
    assert total_vol > 100_000.0, f"Unexpectedly low volume: {total_vol}"
    print("  -> ROUND-TRIP STEP VERIFICATION PASSED\n")
    return len(solids), total_vol, bb


def _inter_vol(a: cq.Workplane, b: cq.Workplane) -> float:
    inter = a.intersect(b)
    return sum(s.Volume() for s in inter.solids().vals())


def audit_dimensions_and_clearances(parts: dict[str, cq.Workplane]) -> None:
    print("=== Controlled Dimensions & Zero-Interference B-Rep Audit ===")
    ff_bb = parts["front_face"].val().BoundingBox()
    lb_bb = parts["lower_body"].val().BoundingBox()
    tc_bb = parts["top_cover"].val().BoundingBox()
    out_bb = parts["outlets"].val().BoundingBox()
    bush_bb = parts["bushing"].val().BoundingBox()
    rk_bb = parts["sw_rocker"].val().BoundingBox()

    metal_depth = lb_bb.ymax - ff_bb.ymin
    total_h = tc_bb.zmax - lb_bb.zmin
    print(f"  19\" Front Plate & Ears (X) : {ff_bb.xlen:.2f} mm (spec {RACK_TOTAL_W:.2f} mm)")
    print(f"  Chassis Body Width (X)     : {lb_bb.xlen:.2f} mm (spec {BODY_W:.2f} mm, clears 450.85 mm rail opening)")
    print(f"  Chassis Metal Height (Z)   : {total_h:.2f} mm (spec {CHASSIS_H:.2f} mm, clears 44.45 mm 1U pitch)")
    print(f"  Chassis Metal Depth (Y)    : {metal_depth:.2f} mm (spec {CHASSIS_TOTAL_D:.2f} mm, Y=[{ff_bb.ymin:.2f}, {lb_bb.ymax:.2f}])")
    print(f"  Rear Outlets Max Y         : {out_bb.ymax:.2f} mm (spec {BODY_REAR_Y + OUTLET_PROJ_Y:.2f} mm)")
    print(f"  Strain Relief Max Y        : {bush_bb.ymax:.2f} mm (spec {BODY_REAR_Y + STRAIN_RELIEF_LEN:.2f} mm)")
    print(f"  Front Breaker Rocker Min Y : {rk_bb.ymin:.2f} mm (clears 58 mm VEVOR glass door by {58.0 + rk_bb.ymin:.2f} mm)")
    print(f"  EIA-310-D Ear Slot Pitch   : {EIA_PITCH_X:.3f} mm H x {EIA_PITCH_Z:.3f} mm V")

    assert abs(ff_bb.xlen - RACK_TOTAL_W) < 0.05
    assert abs(lb_bb.xlen - BODY_W) < 0.05
    assert abs(total_h - CHASSIS_H) < 0.05
    assert abs(metal_depth - CHASSIS_TOTAL_D) < 0.05
    assert abs(ff_bb.ymin - FRONT_FACE_Y) < 0.05
    assert abs(out_bb.ymax - (BODY_REAR_Y + OUTLET_PROJ_Y)) < 0.05
    assert abs(bush_bb.ymax - (BODY_REAR_Y + STRAIN_RELIEF_LEN)) < 0.05

    checks = [
        ("front_face vs lower_body", parts["front_face"], parts["lower_body"]),
        ("lower_body vs top_cover", parts["lower_body"], parts["top_cover"]),
        ("front_face vs top_cover", parts["front_face"], parts["top_cover"]),
        ("sw_bezel vs front_face", parts["sw_bezel"], parts["front_face"]),
        ("sw_rocker vs front_face", parts["sw_rocker"], parts["front_face"]),
        ("sw_rocker vs sw_bezel", parts["sw_rocker"], parts["sw_bezel"]),
        ("outlets vs lower_body", parts["outlets"], parts["lower_body"]),
        ("outlets vs top_cover", parts["outlets"], parts["top_cover"]),
        ("bushing vs lower_body", parts["bushing"], parts["lower_body"]),
        ("bushing vs outlets", parts["bushing"], parts["outlets"]),
        ("busbars vs lower_body", parts["busbars"], parts["lower_body"]),
        ("busbars vs outlets", parts["busbars"], parts["outlets"]),
        ("surge_pcb vs lower_body", parts["surge_pcb"], parts["lower_body"]),
        ("surge_pcb vs outlets", parts["surge_pcb"], parts["outlets"]),
        ("movs vs top_cover", parts["movs"], parts["top_cover"]),
        ("movs vs surge_pcb", parts["movs"], parts["surge_pcb"]),
    ]
    for name, a, b in checks:
        vol = _inter_vol(a, b)
        print(f"  Interference {name:<28s}: {vol:.4f} mm^3")
        assert vol < 0.05, f"Interference detected in {name}: {vol:.3f} mm^3!"
    print("  -> ALL DIMENSION & ZERO-INTERFERENCE ASSERTIONS PASSED!\n")


def _make_vtk_actor(wp: cq.Workplane, rgb: tuple[float, float, float], spec: float = 0.35) -> vtk.vtkActor:
    poly = wp.val().toVtkPolyData(tolerance=0.05, angularTolerance=0.10)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputData(poly)
    normals.ComputePointNormalsOn()
    normals.ComputeCellNormalsOn()
    normals.SplittingOn()
    normals.SetFeatureAngle(35.0)
    normals.Update()

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetColor(*rgb)
    prop.SetSpecular(spec)
    prop.SetSpecularPower(26.0)
    prop.SetAmbient(0.26)
    prop.SetDiffuse(0.74)
    return actor


def _render_single_vtk(
    actors: list[vtk.vtkActor],
    cam_pos: tuple[float, float, float],
    focal: tuple[float, float, float],
    view_up: tuple[float, float, float],
    parallel: bool,
    out_png: Path,
    size: tuple[int, int] = (1000, 680),
    zoom: float = 1.08,
) -> None:
    ren = vtk.vtkRenderer()
    ren.SetBackground(0.95, 0.96, 0.98)
    for a in actors:
        ren.AddActor(a)

    for pos, intensity in [
        ((550, -750, 650), 0.95),
        ((-650, -450, 450), 0.55),
        ((350, 850, 520), 0.65),
        ((-350, 750, -350), 0.30),
    ]:
        lt = vtk.vtkLight()
        lt.SetPosition(*pos)
        lt.SetFocalPoint(*focal)
        lt.SetIntensity(intensity)
        ren.AddLight(lt)

    cam = ren.GetActiveCamera()
    cam.SetPosition(*cam_pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*view_up)
    if parallel:
        cam.ParallelProjectionOn()
    if zoom > 0:
        ren.ResetCamera()
        cam.Zoom(zoom)
    else:
        ren.ResetCameraClippingRange()

    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetSize(*size)
    win.SetMultiSamples(4)
    win.AddRenderer(ren)
    win.Render()

    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()

    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(out_png))
    writer.SetInputConnection(w2i.GetOutputPort())
    writer.Write()


def _compose_4view(
    actors: list[vtk.vtkActor],
    views: list[tuple[str, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float], bool, float]],
    title: str,
    subtitle: str,
    out_path: Path,
) -> None:
    tmp_dir = out_path.parent
    tiles: list[Image.Image] = []
    for idx, (label, cpos, foc, vup, par, zm) in enumerate(views):
        tmp_png = tmp_dir / f"_tmp_{out_path.stem}_{idx}.png"
        _render_single_vtk(actors, cpos, foc, vup, par, tmp_png, size=(1000, 680), zoom=zm)
        img = Image.open(tmp_png).convert("RGB")
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, 1000, 42], fill=(20, 30, 42))
        try:
            font = ImageFont.truetype("arialbd.ttf", 20)
        except Exception:
            font = ImageFont.load_default()
        draw.text((16, 10), label, fill=(245, 248, 252), font=font)
        tiles.append(img)
        tmp_png.unlink(missing_ok=True)

    banner_h = 68
    grid = Image.new("RGB", (2000, 1360 + banner_h), (235, 238, 244))
    draw = ImageDraw.Draw(grid)
    draw.rectangle([0, 0, 2000, banner_h], fill=(12, 24, 34))
    try:
        t_font = ImageFont.truetype("arialbd.ttf", 27)
        s_font = ImageFont.truetype("arial.ttf", 17)
    except Exception:
        t_font = ImageFont.load_default()
        s_font = ImageFont.load_default()
    draw.text((24, 10), title, fill=(255, 255, 255), font=t_font)
    draw.text((24, 42), subtitle, fill=(175, 212, 224), font=s_font)

    for tile, pos in zip(tiles, [(0, banner_h), (1000, banner_h), (0, banner_h + 680), (1000, banner_h + 680)]):
        grid.paste(tile, pos)

    grid.save(out_path)
    print(f"Saved render -> {out_path}")


def main() -> None:
    root = Path(__file__).resolve().parent
    cad_dir = root / "cad"
    renders_dir = root / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)

    step_path = cad_dir / "StarTech_RKPW081915_1U_PDU_AP214.step"
    verify_step(step_path, min_solids=30)

    _, parts = build_pdu_assembly()
    audit_dimensions_and_clearances(parts)

    palette = {
        "front_face": (0.21, 0.23, 0.27),
        "lower_body": (0.18, 0.20, 0.24),
        "top_cover": (0.24, 0.26, 0.30),
        "fasteners": (0.48, 0.50, 0.54),
        "sw_bezel": (0.11, 0.12, 0.14),
        "sw_rocker": (0.88, 0.13, 0.15),
        "led_bezels": (0.11, 0.12, 0.14),
        "led_surge": (0.98, 0.52, 0.08),
        "led_ground": (0.12, 0.85, 0.28),
        "outlets": (0.12, 0.13, 0.15),
        "bushing": (0.13, 0.14, 0.16),
        "busbars": (0.84, 0.54, 0.23),
        "surge_pcb": (0.12, 0.48, 0.21),
        "movs": (0.18, 0.44, 0.86),
        "cord_plug": (0.10, 0.11, 0.12),
        "plug_prongs": (0.86, 0.76, 0.40),
    }

    # 1. Exterior 4-View Verification Render
    ext_actors = [_make_vtk_actor(wp, palette[k]) for k, wp in parts.items()]
    foc = (0.0, 55.0, 21.35)
    _compose_4view(
        ext_actors,
        [
            ("Front-Left Isometric (19\" Ears, LEDs & 15A Breaker)", (-360, -420, 260), foc, (0, 0, 1), False, 1.15),
            ("Rear-Right Isometric (8x NEMA 5-15R & Strain Relief)", (360, 520, 260), foc, (0, 0, 1), False, 1.15),
            ("Front Elevation — Orthographic (482.6 x 42.7 mm, 1U)", (0, -600, 21.35), (0, 0, 21.35), (0, 0, 1), True, 1.15),
            ("Rear Elevation — Orthographic (8x NEMA 5-15R + Cord)", (0, 700, 21.35), (0, 95, 21.35), (0, 0, 1), True, 1.15),
        ],
        "StarTech.com RKPW081915 — 8-Outlet 1U 19-Inch Horizontal Rackmount PDU (STEP AP214)",
        "482.60 W x 95.50 D (metal) x 42.70 H mm  |  EIA-310-D 1U (465.125 x 31.750 mm)  |  120V/15A (12A UL)  |  1800J Surge",
        renders_dir / "StarTech_RKPW081915_4View_Verification.png",
    )

    # 2. Internal Open-Lid Verification Render (hide top_cover & fasteners)
    int_keys = [k for k in parts.keys() if k not in ("top_cover", "fasteners")]
    int_actors = [_make_vtk_actor(parts[k], palette[k]) for k in int_keys]
    foc_int = (0.0, 48.0, 21.0)
    _compose_4view(
        int_actors,
        [
            ("Open-Lid Top-Front Isometric (Busbars, Surge PCB & Breaker)", (-280, -320, 340), foc_int, (0, 0, 1), False, 1.15),
            ("Open-Lid Top-Rear Isometric (8x NEMA 5-15R Housings)", (280, 420, 340), foc_int, (0, 0, 1), False, 1.15),
            ("Top Plan View — Open Lid (Orthographic Internal Clearances)", (0, 55, 650), (0, 55, 21), (0, 1, 0), True, 1.12),
            ("Close-Up: 1800J Surge PCB, MOVs & Left Status LEDs", (-170, -110, 130), (-168, 42, 16), (0, 0, 1), False, -1.0),
        ],
        "StarTech.com RKPW081915 — Open-Lid Internal Architecture & Clearance Audit",
        "1.50 mm Steel U-Channel  |  3x Copper Busbars  |  1800J MOV Surge PCB  |  15A Breaker Housing  |  Zero B-Rep Interference",
        renders_dir / "StarTech_RKPW081915_Internal_Layout.png",
    )


if __name__ == "__main__":
    main()
