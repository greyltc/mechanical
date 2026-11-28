#!/usr/bin/env python3

# %% imports
import build123d as bd
from bd_warehouse.fastener import ClearanceHole, CounterSunkScrew, ThreadedHole
from pathlib import Path
from ocp_vscode import show_object, set_port
import copy

# %% define constants
print("defining constants...")
project_name = "pika holder"

outerd = 110
outer_holes_d = 105.5
inner_holes_d = 55
holes_angle = 120
screw_into_lid = 5  # maximum. reduced by the thickness of the loaded substrate

lidt = 8
supportt = 5

holder_big_screw_buffer = 0

pf_hole_d = 3  # want "H7" tolerance (3.00-3.010) for a 3m6 (3.002-3.008) shaft, so a "3H7" hole
pf_hole_slop = 0.1
pf_spacing = 90

substrate_size = (30,30)
substrate_t = 1.1
substrate_max_t = 2.2
substrate_pocket_tol = 0.2

shim_t = 0.4
mask_t = 0.4

min_space = 1

nubh = 1
nubd = 10
nubpd = 75
lid_stub_h = min_space + substrate_max_t

dowel_len = 20
holder_t = substrate_max_t
stackt_min = lidt + lid_stub_h + shim_t + mask_t + supportt + nubh
dowel_len = stackt_min

print("done defining constants")


# %% build
print("building...")
screw = CounterSunkScrew(size="M3-0.5", fastener_type="iso14581", length=stackt_min+screw_into_lid, simple=False)
big_screw = CounterSunkScrew(size="M6-1", fastener_type="iso14581", length=stackt_min-holder_big_screw_buffer-nubh, simple=False)

threads = []  # need to manage threads myself for now: https://github.com/gumyr/bd_warehouse/issues/79
thist = lidt
with bd.BuildPart() as lid:
    with bd.BuildSketch(bd.Plane.XY):
        bd.Circle(outerd/2)
    bd.extrude(amount=-thist)

    top_face = lid.faces().sort_by(bd.Axis.Z)[-1]
    bot_face = lid.faces().sort_by(bd.Axis.Z)[0]

    with bd.BuildSketch(top_face):
        with bd.PolarLocations(radius=nubpd/2, count=3):
            bd.Circle(nubd/2)
    bd.extrude(amount=nubh)

    with bd.Locations(top_face):
        ClearanceHole(big_screw)
        with bd.PolarLocations(radius=outer_holes_d/2, count=3):
            ClearanceHole(screw, counter_sunk=False)
    screw.hole_locations.pop()
    screw.hole_locations.pop()
    screw.hole_locations.pop()

    with bd.BuildSketch(bot_face):
        with bd.PolarLocations(radius=inner_holes_d/2, count=4, start_angle=45):
            bd.Rectangle(substrate_size[0],substrate_size[1], rotation=45)
    bd.extrude(amount=lid_stub_h)

    with bd.Locations(bot_face.offset(lid_stub_h)):
        with bd.PolarLocations(radius=inner_holes_d/2, count=4, start_angle=45):
            ClearanceHole(big_screw)
    big_screw.hole_locations.pop()
    big_screw.hole_locations.pop()
    big_screw.hole_locations.pop()
    big_screw.hole_locations.pop()

    with bd.BuildSketch(top_face):
        with bd.PolarLocations(radius=pf_spacing/2, count=2, start_angle=90):
            bd.SlotCenterPoint((0,0), (1,0), pf_hole_d + pf_hole_slop)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

thist = holder_t
with bd.BuildPart() as holder:
    with bd.BuildSketch(bd.Plane.XY.offset(bot_face.location.position.Z - lid_stub_h - substrate_t + holder_t)):
        bd.Circle(outerd/2)
    bd.extrude(amount=-thist)

    bot_face = holder.faces().sort_by(bd.Axis.Z)[0]
    top_face = holder.faces().sort_by(bd.Axis.Z)[-1]

    with bd.Locations(bot_face):
        with bd.PolarLocations(radius=outer_holes_d/2, count=3):
            ClearanceHole(screw, counter_sunk=False)
    screw.hole_locations.pop()
    screw.hole_locations.pop()
    screw.hole_locations.pop()

    with bd.Locations(top_face):
        ClearanceHole(big_screw, depth=thist, counter_sunk=False)
    big_screw.hole_locations.pop()

    with bd.BuildSketch(top_face):
        with bd.PolarLocations(radius=inner_holes_d/2, count=4, start_angle=-45):
            bd.Rectangle(substrate_size[0]+substrate_pocket_tol,substrate_size[1]+substrate_pocket_tol, rotation=45)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

    with bd.BuildSketch(top_face):
        with bd.Locations((0, +pf_spacing/2)):
            bd.SlotCenterPoint((0,0), (0,1), pf_hole_d + pf_hole_slop)
        with bd.Locations((0, -pf_spacing/2)):
            bd.Circle((pf_hole_d + pf_hole_slop)/2)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

layers = ("spacer_shim_thin",)
shim_shapes = bd.import_dxf("../../layouts/oxford/master.dxf", layers=layers)
shim_sketches = [bd.make_face(item) for item in shim_shapes]
thist=shim_t
with bd.BuildPart() as shim:
    with bd.BuildSketch(bd.Plane.XY.offset(bot_face.location.position.Z)):
        bd.Circle(outerd/2)
        with bd.GridLocations(2*(2 ** 0.5)/2*(inner_holes_d/2),2*(2 ** 0.5)/2*(inner_holes_d/2), 2, 2):
            bd.add(shim_sketches, mode=bd.Mode.SUBTRACT)
    bd.extrude(amount=-thist)

    bot_face = shim.faces().sort_by(bd.Axis.Z)[0]
    top_face = shim.faces().sort_by(bd.Axis.Z)[-1]

    with bd.Locations(bot_face):
        with bd.PolarLocations(radius=outer_holes_d/2, count=3):
            ClearanceHole(screw, counter_sunk=False)
    screw.hole_locations.pop()
    screw.hole_locations.pop()
    screw.hole_locations.pop()

    with bd.Locations(top_face):
        ClearanceHole(big_screw, depth=thist, counter_sunk=False)
    big_screw.hole_locations.pop()

    with bd.BuildSketch(top_face):
        with bd.Locations((0, +pf_spacing/2)):
            bd.SlotCenterPoint((0,0), (0,1), pf_hole_d + pf_hole_slop)
        with bd.Locations((0, -pf_spacing/2)):
            bd.Circle((pf_hole_d + pf_hole_slop)/2)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

layers = ("tc_metal", "px_elec_sm_upp_2", "px_elec_sm_upp_4", "px_elec_sm_upp_6", "px_elec_sm_low_1", "px_elec_sm_low_3", "px_elec_sm_low_5")
mask_shapes = bd.import_dxf("../../layouts/oxford/master.dxf", layers=layers)
mask_sketches = [bd.make_face(item) for item in mask_shapes]
thist=mask_t
with bd.BuildPart() as mask:
    with bd.BuildSketch(bd.Plane.XY.offset(bot_face.location.position.Z)):
        bd.Circle(outerd/2)
        with bd.GridLocations(2*(2 ** 0.5)/2*(inner_holes_d/2),2*(2 ** 0.5)/2*(inner_holes_d/2), 2, 2):
            bd.add(mask_sketches, mode=bd.Mode.SUBTRACT)
    bd.extrude(amount=-thist)

    bot_face = mask.faces().sort_by(bd.Axis.Z)[0]
    top_face = mask.faces().sort_by(bd.Axis.Z)[-1]

    with bd.Locations(bot_face):
        with bd.PolarLocations(radius=outer_holes_d/2, count=3):
            ClearanceHole(screw, counter_sunk=False)
    screw.hole_locations.pop()
    screw.hole_locations.pop()
    screw.hole_locations.pop()

    with bd.Locations(top_face):
        ClearanceHole(big_screw, depth=thist, counter_sunk=False)
    big_screw.hole_locations.pop()

    with bd.BuildSketch(top_face):
        with bd.Locations((0, +pf_spacing/2)):
            bd.SlotCenterPoint((0,0), (0,1), pf_hole_d + pf_hole_slop)
        with bd.Locations((0, -pf_spacing/2)):
            bd.Circle((pf_hole_d + pf_hole_slop)/2)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

thist = supportt
with bd.BuildPart() as support:
    with bd.BuildSketch(bd.Plane.XY.offset(bot_face.location.position.Z)):
        bd.Circle(outerd/2)
    bd.extrude(amount=-thist)

    support_bot_face = support.faces().sort_by(bd.Axis.Z)[0]
    support_top_face = support.faces().sort_by(bd.Axis.Z)[-1]

    with bd.Locations(support_bot_face):
        with bd.PolarLocations(radius=outer_holes_d/2, count=3):
            ClearanceHole(screw)

    with bd.Locations(support_top_face):
        th = ThreadedHole(big_screw, depth=thist-holder_big_screw_buffer, counter_sunk=False, simple=False)
        for loc in th.thread_locations:
            threads.append(copy.copy(th.thread).moved(loc))
        big_screw.hole_locations.pop()

    with bd.BuildSketch(support_top_face):
        with bd.PolarLocations(radius=inner_holes_d/2, count=4, start_angle=-45):
            bd.RectangleRounded(substrate_size[0]+substrate_pocket_tol,substrate_size[1]+substrate_pocket_tol, radius=2.5, rotation=45)
    bd.extrude(amount=-thist, taper=-30, mode=bd.Mode.SUBTRACT)

    with bd.BuildSketch(support_top_face):
        with bd.PolarLocations(radius=pf_spacing/2, count=2, start_angle=90):
            bd.Circle(pf_hole_d/2)
    bd.extrude(amount=-thist, mode=bd.Mode.SUBTRACT)

for thread in threads:
    support.part += thread

with bd.BuildPart() as substrates:
    with bd.BuildSketch(bd.Plane.XY.offset(-lidt - lid_stub_h)):
        with bd.PolarLocations(radius=inner_holes_d/2, count=4, start_angle=-45):
            bd.Rectangle(substrate_size[0], substrate_size[1], rotation=45)
    bd.extrude(amount=-substrate_t)

with bd.BuildPart() as dowels:
    with bd.BuildSketch(bd.Plane.XY.offset(support_bot_face.location.position.Z)):
        with bd.PolarLocations(radius=pf_spacing/2, count=2, start_angle=90):
            bd.Circle(pf_hole_d/2)
    bd.extrude(amount=dowel_len)

print("done building")


# %% assemble geometry
print("assembling geometry...")
children = []

lid.part.label = "lid"
children.append(lid.part)

holder.part.label = "holder"
children.append(holder.part)

shim.part.label = "shim"
children.append(shim.part)

mask.part.label = "mask"
children.append(mask.part)

support.part.label = "support"
children.append(support.part)

substrates.part.label = "substrates"
substrates.part.color = "Blue"
children.append(substrates.part)

dowels.part.label = "dowels"
dowels.part.color = "Gray"
children.append(dowels.part)

for loc in screw.hole_locations:
    children.append(copy.copy(screw).moved(loc))
for loc in big_screw.hole_locations:
    children.append(copy.copy(big_screw).moved(loc))

asy = bd.Compound(label=project_name, children=children)
print("done assembling geometry")


# %% draw
print("drawing...")
if "show_object" in locals():
    #set_port(3939)
    show_object(asy, clear=True)
print("done drawing")

# %% export brep
#print("exporting brep...")
#bd.export_brep(asy, "asy.brp")
#print("done exporting brep")

# %% export step
print("exporting step...")
bd.export_step(asy, "asy.step")
print("done exporting step")


# %%