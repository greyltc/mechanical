#!/usr/bin/env python3

# %% imports
import math
import build123d as bd
from bd_warehouse.fastener import CounterSunkScrew, ClearanceHole, HexNut
from pathlib import Path
from ocp_vscode import show_object, set_port
print(f"using build123d v{bd.__version__}")

# %% load models
print("loading models...")
tplate = {"active": False, "path": Path(), "label": "", "project": "", "model": None}
models = {}
models["vacbase"] = tplate.copy() | {"label": "vacbase", "project": "pinbed"}
models["heaters"] = tplate.copy() | {"label": "heaters", "project": "pinbed"}
models["topvac"] = tplate.copy() | {"label": "topvac", "project": "pinbed"}
models["vacpos"] = tplate.copy() | {"label": "vacpos", "project": "pinbed"}
models["vacpcb"] = tplate.copy() | {"label": "vacpcb", "project": "pinbed"}
models["botpcb"] = tplate.copy() | {"label": "botpcb", "project": "pinbed"}
models["vacpush"] = tplate.copy() | {"label": "vacpush", "project": "pinbed"}
models["lightmask6"] = tplate.copy() | {"label": "lightmask6", "project": "pinbed"}
models["lightmask4"] = tplate.copy() | {"label": "lightmask4", "project": "pinbed"}
models["lightmask2"] = tplate.copy() | {"label": "lightmask2", "project": "pinbed"}
models["lightmask1cm"] = tplate.copy() | {"label": "lightmask1cm", "project": "pinbed"}
models["inchlocatormask"] = tplate.copy() | {"label": "inchlocatormask", "project": "pinbed"}
models["inchmetalevapmask"] = tplate.copy() | {"label": "inchmetalevapmask", "project": "pinbed"}
models["substrate"] = tplate.copy() | {"label": "substrate", "project": "pinbed"}
models["fitting"] = tplate.copy() | {"label": "fitting", "project": "pinbed", "path": Path(__file__).parent / "176-1847plus176-1850.step"}



projects_dir = Path(__file__).parent.parent

# pick what to activate/load from file
models["vacbase"].update(active=False)  # don't load from step
models["heaters"].update(active=False)  # don't load from step
models["topvac"].update(active=False)  # don't load from step
models["vacpos"].update(active=False)  # don't load from step
models["vacpcb"].update(active=False)  # don't load from step
models["botpcb"].update(active=False)  # don't load from step
models["vacpush"].update(active=False)  # don't load from step
models["lightmask6"].update(active=False)  # don't load from step
models["lightmask4"].update(active=False)  # don't load from step
models["lightmask2"].update(active=False)  # don't load from step
models["lightmask1cm"].update(active=False)  # don't load from step
models["inchlocatormask"].update(active=False)  # don't load from step
models["inchmetalevapmask"].update(active=False)  # don't load from step
models["substrate"].update(active=False)  # don't load from step
models["fitting"].update(active=True)  # load from step

# load the active models
for name, val in models.items():
    if models[name]["active"]:
        if not models[name]["path"].is_file():
            models[name].update(path=projects_dir / models[name]["project"] / f"{models[name]["project"]}.step")
        models[name].update(model=bd.import_step(models[name]["path"]))
print("done loading models")

# %% define constants
print("defining constants...")
project_name = "wl sheet holder"

maskt = 0.4
mask_pin_holed = 2

dowel_pressholed = 3
dowel_clearfudge = 0.2
dowel_clearholed = 3 + dowel_clearfudge

# vac
bigsubsxy = (30, 30)
smallsubsxy = (25, 25)
max_subs = (max(bigsubsxy[0], smallsubsxy[0]), max(bigsubsxy[1], smallsubsxy[1]))
bigsubs_spacing = (10, 10)
subsperiodxy = (bigsubsxy[0] + bigsubs_spacing[0], bigsubsxy[1] + bigsubs_spacing[1])
vacxy = ((max_subs[0]+bigsubs_spacing[0])*2, (max_subs[1]+bigsubs_spacing[1])*2)
vacxypull = 0.2  # bring the outer walls in by this much so we can easily pack properly
vacxyp = (vacxy[0] - vacxypull, vacxy[1] - vacxypull)  # size after pulling in
topvacz = 5
outerScrew = CounterSunkScrew(size="M4-0.7", length=16, simple=True)  # square nut is rs 837-284, a 7mm square
innerScrew = CounterSunkScrew(size="M6-1", length=16, simple=True)  # coupler is rs 837-284, a 7mm square
vacholed = 1
dhcenter_from_edge = 1 + dowel_pressholed/2
dowel_places = []
dowel_places.append((-vacxy[0]/2 + dhcenter_from_edge, -vacxy[1]/2 + dhcenter_from_edge))
dowel_places.append((+vacxy[0]/2 - dhcenter_from_edge, +vacxy[1]/2 - dhcenter_from_edge))
maxmilld = 2

crad = math.sqrt((subsperiodxy[0]/2)**2 + (subsperiodxy[1]/2)**2)

# vac pos
# pins are P70-6000045R
bigsubs_fudge = 0.2
smallsubs_fudge = 0.1
nomsit = 0.2
nom_wrk_h = 2.10  # F = 0.39N
posz = nom_wrk_h - nomsit
milerd = 5
is_laser_cut = True  # changes the way the pocket ears are

# vac pcb
spring_pin_locs = []
pin_spacing = (2.54, 24)
pad_spacing = pin_spacing[0] * 2
#pdd = 12  # for a to5 photodiode
pdd = 8  # for a to46 photodiode

# pusher
pusherz = 5
lightholeangle = 20  # degrees

pin_pcb_holed = 1.1
for subs in bd.GridLocations(subsperiodxy[0], subsperiodxy[1], 2, 2):
    for devpinspot in bd.GridLocations(pad_spacing, pin_spacing[1], 3, 2):
        spring_pin_locs.append((subs.center().X + devpinspot.center().X + pin_spacing[0]/2, subs.center().Y + devpinspot.center().Y))
        spring_pin_locs.append((subs.center().X + devpinspot.center().X - pin_spacing[0]/2, subs.center().Y + devpinspot.center().Y))
pin_pcb_z = 1.6

# pixel light mask shapes and locations
bigpx_area = 100
medpx_area = 25
bigpx_width = 21.5
px_filletr = 0.5
px_row_gap = 4
bigpx_height = (bigpx_area-px_filletr*px_filletr*(math.pi-4))/bigpx_width
medpx_height = bigpx_height
medpx_width = (medpx_area-px_filletr*px_filletr*(math.pi-4))/medpx_height
pxperiod = ((bigpx_width - medpx_width)/2 , px_row_gap+bigpx_height)

locatorz = 0.4

# cm metal mask details
inner_bit = (10.5, 10.5)
outer_bit = (15, 15)
flap_width = 2.54
neck_width = 2.54


inchlayout = False
if inchlayout:  # for small substrates
    thissubsxy = smallsubsxy
    thissubs_fudge = smallsubs_fudge
else:  # for big (normal) substrates
    thissubsxy = bigsubsxy
    thissubs_fudge = bigsubs_fudge

pdy_offset = ((pin_spacing[1]+pin_spacing[0])/2 - (thissubsxy[0] + thissubs_fudge)/2)/2

# heater part number: CSH-101100/120V. 100W max
heaterz = 25
heaterd = 6.35  # tolerance for bore is -0/+0.025mm

# base
heater_depth = 3
basez = heaterd+2*heater_depth
coupler = HexNut(size="M6-1", fastener_type= "iso4032", simple=True)  # coupler is rs 837-284, a 7mm square
cplr_pocket_fudge = 0.3  # add fudge to pocket to allow for easy fit
cplrf2f = coupler.nut_data["s"]
cplrd = coupler.nut_diameter
cplrz = 20  # 20mm z is wurth part 970200611
fitting_wallz = 1

# rtd is RS part 262-3180 or TE part NB-PTCO-035. fix in place with MG 9460TC-3ML
rtdpocket = (2.5, 15, 0.4)
epoxy_pocket = (4, 15, 1)

nfit = HexNut(size="M5-0.8", fastener_type= "iso4032", simple=True)  # fitting nut
fitting_holemov = 3

nut_depth = 5
nut_pocket_width = 8
nut_pocket_z = 5

# bot pcb stanoffs are wurth part 971050151
# big idc cable is multicomp pro part MP012851

print("done defining constants")


# %% build
print("building...")
for name, val in models.items():
    if models[name]["active"]:
        print(f"skipping {name} model build because it's already loaded")
    else:
        print(f"doing {name} model build because it's not loaded")
        if name == "vacbase":
            boxsize = vacxyp + (basez,)
            with bd.BuildPart() as bp:
                bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0])
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1])

                # outer corner fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z), radius=dhcenter_from_edge)

                # # square nut pockets
                # with bd.BuildSketch(
                #     bp.faces().sort_by(sort_by=bd.Axis.X)[-1],
                #     bp.faces().sort_by(sort_by=bd.Axis.X)[0],
                #     bp.faces().sort_by(sort_by=bd.Axis.Y)[-1],
                #     bp.faces().sort_by(sort_by=bd.Axis.Y)[0],
                #     ):
                #     with bd.Locations((basez/2 - nut_pocket_z/2 - nut_depth, 0)):
                #         with bd.GridLocations(0, nut_pocket_width, 1, 2):
                #             sc = bd.Circle(nut_pocket_z/2)
                #         bd.make_hull(sc.edges())
                # bd.extrude(amount=-nut_pocket_width, mode=bd.Mode.SUBTRACT)

                

                # connecting screw holes
                with bd.Locations(topplane):
                    with bd.PolarLocations(radius=min(vacxy)/2*0.9, count=4):
                        ClearanceHole(outerScrew, depth=basez, counter_sunk=False)

                # coupler/retainer nut pocket
                with bd.BuildSketch(topplane) as top:
                    bd.RectangleRounded(coupler.nut_data["s"]+cplr_pocket_fudge, coupler.nut_diameter+cplr_pocket_fudge, radius=coupler.nut_diameter/4)
                bd.extrude(amount=-coupler.nut_thickness, mode=bd.Mode.SUBTRACT)

                # fitting nut pocket
                with bd.BuildSketch(topplane):
                    with bd.Locations((crad-fitting_holemov, 0)):
                        bd.RectangleRounded(nfit.nut_data["s"]+cplr_pocket_fudge, nfit.nut_diameter+cplr_pocket_fudge, radius=nfit.nut_diameter/4)
                bd.extrude(amount=-basez+fitting_wallz, mode=bd.Mode.SUBTRACT)

                # fitting nut hole
                with bd.BuildSketch(topplane):
                    with bd.Locations((crad-fitting_holemov, 0)):
                        bd.Circle(nfit.clearance_hole_diameters["Close"]/2)
                bd.extrude(amount=-basez, mode=bd.Mode.SUBTRACT)

                # heater bores
                with bd.Locations(topplane.offset(-heater_depth-heaterd/2)):
                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations(bd.Rotation(0, 0, 45) * bd.Rotation(0, 90, 0) * bd.Location((0, 0, -heaterz/2))):  # unrotate, lay down, shift to end of bore
                            bd.Cylinder(heaterd/2, (vacxy[0] - subsperiodxy[0])/2 + heaterz/2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN), mode=bd.Mode.SUBTRACT)
                            # wire places
                            with bd.Locations((0, 0, (vacxy[0] - subsperiodxy[0])/2 + heaterz/2 - 2)):
                                bd.Box(basez-heater_depth-heaterd/2, epoxy_pocket[0], heaterd, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN), mode=bd.Mode.SUBTRACT)

                # rtd pocket
                rtdpocket = (2.5, 15, 0.4)
                epoxy_pocket = (4, 15, 1)
                with bd.BuildSketch(botplane):
                    with bd.Locations((-vacxy[0]/2, -subsperiodxy[1]/2)):
                        bd.Circle(epoxy_pocket[0]/2)
                        with bd.Locations((epoxy_pocket[1]-epoxy_pocket[0]/2, 0)):
                            bd.Circle(epoxy_pocket[0]/2)
                    bd.make_hull()
                bd.extrude(amount=-epoxy_pocket[2], mode=bd.Mode.SUBTRACT)
                with bd.BuildSketch(botplane):
                    with bd.Locations((-vacxy[0]/2, -subsperiodxy[1]/2)):
                        bd.Circle(rtdpocket[0]/2)
                        with bd.Locations((rtdpocket[1]-rtdpocket[0]/2, 0)):
                            bd.Circle(rtdpocket[0]/2)
                    bd.make_hull()
                bd.extrude(amount=-epoxy_pocket[2] - rtdpocket[2], mode=bd.Mode.SUBTRACT)

                # bottomup centerscrew
                with bd.Locations(botplane):
                    ClearanceHole(innerScrew, depth=basez, counter_sunk=True)

        elif name == "heaters":
            with bd.BuildPart() as bp:
                with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                    with bd.Locations([bd.Location((0, 0), angle = 45)]):  # unrotate
                        bd.Cylinder(heaterd/2, heaterz, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER), rotation=bd.Rotation(0, 90, 0))

        elif name == "topvac":
            boxsize = vacxyp + (topvacz,)
            with bd.BuildPart() as bp:
                bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0])
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1])

                #face = bp.faces().sort_by(sort_by=bd.Axis.Z)[-1]
                #sketchplane = bd.Plane(origin=face.center(bd.CenterOf.BOUNDING_BOX), x_dir=face.center_location.x_axis.direction, z_dir=face.center_location.z_axis.direction)

                # vac holes
                with bd.BuildSketch(topplane) as top:
                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations([bd.Location((0, 0), angle = 45)]):  # unrotate
                            vc0 = bd.Circle(vacholed/2)
                            with bd.GridLocations(pxperiod[0], pxperiod[1], 3, 2):
                                vc1 = bd.Circle(vacholed/2)
                bd.extrude(amount=-topvacz, mode=bd.Mode.SUBTRACT)

                # chamfer the vac holes
                bd.chamfer(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1].edges().filter_by(bd.GeomType.CIRCLE), length=0.3)

                # outer corner fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z), radius=dhcenter_from_edge)

                # pressfit dowel holes
                with bd.BuildSketch(topplane) as top:
                    with bd.Locations(dowel_places):
                        bd.Circle(dowel_pressholed/2)
                bd.extrude(amount=-topvacz, mode=bd.Mode.SUBTRACT)

                # csk screws
                with bd.Locations(topplane):
                    ClearanceHole(innerScrew, depth=topvacz, counter_sunk=False)
                    with bd.PolarLocations(radius=min(vacxy)/2*0.9, count=4):
                        ClearanceHole(outerScrew, depth=topvacz)

                # vac pocket
                with bd.BuildSketch(botplane) as bot:
                    bd.Circle(crad+maxmilld/2)
                    bd.Circle(crad-maxmilld/2, mode=bd.Mode.SUBTRACT)
                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations([bd.Location((0, 0), angle = -45)]):  # unrotate
                            vr = bd.Rectangle(pxperiod[0]*2+maxmilld, pxperiod[1]+maxmilld)
                            bd.fillet(vr.vertices(), radius=maxmilld/2)
                bd.extrude(amount=-1, mode=bd.Mode.SUBTRACT)

        elif name == "vacpos":
            boxsize = vacxyp + (posz,)
            with bd.BuildPart() as bp:
                bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0])
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1])

                # outer corner fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z), radius=dhcenter_from_edge)

                with bd.BuildSketch(topplane) as top:
                    # round dowel clearance hole
                    with bd.Locations(dowel_places[0]):
                        bd.Circle((dowel_clearholed)/2)
                    # oblong dowel clearance hole
                    with bd.Locations((dowel_places[1][0]-0.2, dowel_places[1][1]-0.2), (dowel_places[1][0]+0.2, dowel_places[1][1]+0.2)):
                        fh = bd.Circle((dowel_clearholed)/2)
                    bd.make_hull(fh.edges())

                    # substrate pockets
                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations([bd.Location((0, 0), angle = 45)]):  # unrotate
                            bd.Rectangle(thissubsxy[0] + thissubs_fudge, thissubsxy[1] + thissubs_fudge, rotation=0)

                            # pinholes
                            with bd.GridLocations(pin_spacing[0], pin_spacing[1], 6, 2):
                                bd.Circle(mask_pin_holed/2)

                            if is_laser_cut:
                                # to allow for tweezers
                                with bd.Locations((0, thissubsxy[1]/2 + thissubs_fudge)):
                                    bd.Circle(3*pin_spacing[0])
                            else:
                                # to allow for milling (and tweezers)
                                with bd.GridLocations(thissubsxy[0] + thissubs_fudge, thissubsxy[1] + thissubs_fudge - milerd, 2, 2):
                                    bd.Circle(milerd/2)

                            # device #1 indicator
                            with bd.Locations((3*pin_spacing[0], thissubsxy[1]/2 + thissubs_fudge)):
                                bd.Circle(mask_pin_holed/2)

                # center screw hole
                with bd.Locations(topplane):
                    ClearanceHole(innerScrew, depth=topvacz, counter_sunk=False)

                bd.extrude(amount=-posz, mode=bd.Mode.SUBTRACT)

        elif name == "vacpcb":
            boxsize = (vacxyp[0]+4*2.54 + vacxypull/2, vacxyp[1], pin_pcb_z)
            with bd.BuildPart() as bp:
                with bd.Locations((-(4*2.54 + vacxypull/2)/2,0,0)):
                    bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0]).shift_origin(bd.Axis.Z)
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1]).shift_origin(bd.Axis.Z)

                with bd.BuildSketch(topplane) as top:
                    # round dowel clearance hole
                    with bd.Locations(dowel_places[0]):
                        bd.Circle((dowel_clearholed)/2)
                    # oblong dowel clearance hole
                    with bd.Locations((dowel_places[1][0]-0.2, dowel_places[1][1]-0.2), (dowel_places[1][0]+0.2, dowel_places[1][1]+0.2)):
                        fh = bd.Circle((dowel_clearholed)/2)
                    bd.make_hull(fh.edges())

                    # pdotodiode keepout (looks like a hole, but will not be)
                    with bd.Locations([(subsperiodxy[0]/2, pdy_offset)]):
                        bd.Circle(pdd/2)

                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations([bd.Location((0, 0), angle = 45)]):  # unrotate
                            # lightholes
                            ff = bd.Rectangle(thissubsxy[0] + thissubs_fudge, pin_spacing[1]-pin_spacing[0], rotation=0)
                            bd.fillet(ff.vertices(), radius=3)

                            # pinholes
                            with bd.GridLocations(pin_spacing[0], pin_spacing[1], 6, 2):
                                bd.Circle(pin_pcb_holed/2)

                bd.extrude(amount=-posz, mode=bd.Mode.SUBTRACT)

                # center screw hole
                with bd.Locations(topplane):
                    ClearanceHole(innerScrew, depth=topvacz, counter_sunk=False)

                # outer corner fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z), radius=dhcenter_from_edge)

        elif name == "vacpush":
            boxsize = vacxyp + (pusherz,)
            with bd.BuildPart() as bp:
                bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0]).shift_origin(bd.Axis.Z)
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1]).shift_origin(bd.Axis.Z)

                # edge fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z) + bp.faces().sort_by(sort_by=bd.Axis.Z)[-1].edges(), radius=dhcenter_from_edge)

                with bd.BuildSketch(topplane) as top:
                    # round dowel clearance hole
                    with bd.Locations(dowel_places[0]):
                        bd.Circle((dowel_clearholed)/2)
                    # oblong dowel clearance hole
                    with bd.Locations((dowel_places[1][0]-0.2, dowel_places[1][1]-0.2), (dowel_places[1][0]+0.2, dowel_places[1][1]+0.2)):
                        fh = bd.Circle((dowel_clearholed)/2)
                    bd.make_hull(fh.edges())
                    # pdotodiode hole
                    with bd.Locations([(subsperiodxy[0]/2, pdy_offset)]):
                        bd.Circle(pdd/2)
                bd.extrude(amount=-pusherz, mode=bd.Mode.SUBTRACT)

                # lightholes
                with bd.BuildSketch(botplane) as bot:
                    with bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                        with bd.Locations([bd.Location((0, 0), angle = -45)]):  # unrotate
                            # lightholes
                            ff = bd.Rectangle(thissubsxy[0] + thissubs_fudge, pin_spacing[1]+pin_spacing[0], rotation=0)
                            bd.fillet(ff.vertices(), radius=3)
                bd.extrude(amount=-pusherz, taper=-lightholeangle, mode=bd.Mode.SUBTRACT)

                # center screw hole
                with bd.Locations(topplane):
                    ClearanceHole(innerScrew, depth=topvacz, counter_sunk=False)

        elif name == "botpcb":
            boxsize = (vacxyp[0]+4*2.54 + vacxypull/2, vacxyp[1], pin_pcb_z)
            with bd.BuildPart() as bp:
                with bd.Locations((-(4*2.54 + vacxypull/2)/2,0,0)):
                    bd.Box(*boxsize, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                botplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[0]).shift_origin(bd.Axis.Z)
                topplane = bd.Plane(bp.faces().sort_by(sort_by=bd.Axis.Z)[-1]).shift_origin(bd.Axis.Z)

                # outer corner fillets
                bd.fillet(bp.edges().filter_by(bd.Axis.Z), radius=dhcenter_from_edge)

                with bd.Locations(topplane):
                    # standoff screw holes
                    with bd.PolarLocations(radius=min(vacxy)/2*0.9, count=4):
                        ClearanceHole(outerScrew, depth=basez, counter_sunk=False)

        elif name == "substrate":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    bd.Rectangle(*thissubsxy)
                bd.extrude(amount=nomsit)

        elif name == "lightmask6":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    tr = bd.Rectangle(*thissubsxy)

                    # pixels
                    with bd.GridLocations(pxperiod[0], pxperiod[1], 3, 2):
                        tr = bd.Rectangle(medpx_width, medpx_height, mode=bd.Mode.SUBTRACT)
                        bd.fillet(tr.vertices(), radius=px_filletr)

                    # pinholes
                    with bd.GridLocations(pin_spacing[0], pin_spacing[1], 6, 2):
                        bd.Circle(mask_pin_holed/2, mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=maskt)

        elif name == "lightmask4":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    tr = bd.Rectangle(*thissubsxy)

                    # smallpixels
                    with bd.Locations([(0, -pxperiod[1]/2)]):
                        with bd.GridLocations(pxperiod[0], pxperiod[1], 3, 1):
                            tr = bd.Rectangle(medpx_width, medpx_height, mode=bd.Mode.SUBTRACT)
                            bd.fillet(tr.vertices(), radius=px_filletr)

                    # pinholes
                    with bd.Locations([(0, -pin_spacing[1]/2)]):
                        with bd.GridLocations(pin_spacing[0], pin_spacing[1], 6, 1):
                            bd.Circle(mask_pin_holed/2, mode=bd.Mode.SUBTRACT)

                    # big pixel
                    with bd.Locations([(0, -pxperiod[1]/2)]):
                        tr = bd.Rectangle(bigpx_width, medpx_height, mode=bd.Mode.SUBTRACT)
                        bd.fillet(tr.vertices(), radius=px_filletr)

                    # pinholes
                    with bd.Locations([(0, -pin_spacing[1]/2)]):
                        with bd.GridLocations(pin_spacing[0], pin_spacing[1], 2, 1):
                            bd.Circle(mask_pin_holed/2, mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=maskt)

        elif name == "lightmask2":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    tr = bd.Rectangle(*thissubsxy)

                    # pixels
                    with bd.GridLocations(pxperiod[0], pxperiod[1], 1, 2):
                        tr = bd.Rectangle(bigpx_width, medpx_height, mode=bd.Mode.SUBTRACT)
                        bd.fillet(tr.vertices(), radius=px_filletr)

                    # pinholes
                    with bd.GridLocations(pin_spacing[0], pin_spacing[1], 2, 2):
                        bd.Circle(mask_pin_holed/2, mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=maskt)

        elif name == "lightmask1cm":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    bd.Rectangle(*thissubsxy)

                    # pixel
                    bd.Rectangle(10, 10, mode=bd.Mode.SUBTRACT)

                    # pinholes
                    with bd.Locations([(0, +pin_spacing[1]/2)]):
                        with bd.GridLocations(pin_spacing[0], pin_spacing[1], 2, 1):
                            bd.Circle(mask_pin_holed/2, mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=maskt)

        elif name == "inchlocatormask":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    bd.Rectangle(*bigsubsxy)

                    # small substrate placement
                    bd.Rectangle(smallsubsxy[0] + smallsubs_fudge, smallsubsxy[1]+smallsubs_fudge, mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=locatorz)

        elif name == "inchmetalevapmask":
            with bd.BuildPart() as bp:
                with bd.BuildSketch() as bs:
                    bd.Rectangle(*bigsubsxy)
                    bd.Rectangle(*outer_bit, mode=bd.Mode.SUBTRACT)
                    bd.Rectangle(*inner_bit)

                    # flap connection
                    with bd.Locations((0, -((outer_bit[1]/2+inner_bit[1]/2))/2)) as flaploc:
                        fr = bd.Rectangle(flap_width, (outer_bit[1]-inner_bit[1])/2)

                    # neck
                    with bd.Locations([(0, +pin_spacing[1]/2)]) as neckloc:
                        nb = bd.Rectangle(neck_width, pin_spacing[1]/2-outer_bit[1]/2, align=(bd.Align.CENTER, bd.Align.MIN), mode=bd.Mode.SUBTRACT, rotation=180)

                    # pinholes
                    with bd.Locations([(0, +pin_spacing[1]/2)]):
                        with bd.GridLocations(pin_spacing[0], pin_spacing[1], 2, 1):
                            pb = bd.Circle(mask_pin_holed/2)
                        bd.make_hull(pb.edges(), mode=bd.Mode.SUBTRACT)
                bd.extrude(amount=maskt)

        models[name].update(model=bp.part)
        models[name].update(active=True)
print("done building")


# %% assemble geometry
print("assembling geometry...")
children = []

# deactivate some to not include them in the assembly
models["lightmask6"].update(active=False)
models["lightmask4"].update(active=False)
#models["lightmask2"].update(active=False)
models["inchlocatormask"].update(active=False)
models["lightmask1cm"].update(active=False)
models["inchmetalevapmask"].update(active=False)

for name, val in models.items():
    if models[name]["active"]:
        model = models[name]["model"]
        model.label = models[name]["label"]
        if name == "botpcb":
            model.color = "green"
            zfloor = -topvacz-nomsit-basez-pin_pcb_z-20
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
            bpcbol = bd.ExportDXF()
            bpcbol.add_layer("outline")
            bpcbol.add_shape(model.faces().sort_by(sort_by=bd.Axis.Z)[-1], layer="outline")
            bpcbol.write( Path(__file__).parent / "botpcb_outline.dxf")
        if name == "vacbase":
            zfloor = -topvacz-nomsit-basez
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
        if name == "heaters":
            model.color = "red"
            zfloor = -topvacz-nomsit-heaterd/2-heater_depth
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
        if name == "topvac":
            zfloor = -topvacz-nomsit
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
        if name == "substrate":
            model.color = "blue"
            zfloor = -nomsit
            for subsloc in bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                tform = subsloc * bd.Location((0, 0, zfloor)) * bd.Rotation(0, 0, 45)
                children.append(tform * model)
        if name == "vacpos":
            model.color = "gray"
            zfloor = -nomsit
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
        if name in ("lightmask6", "lightmask4", "lightmask2", "lightmask1cm", "inchlocatormask", "inchmetalevapmask"):
            model.color = "black"
            zfloor = 0
            for maskloc in bd.PolarLocations(radius=crad, start_angle=45, count=4, rotate=True):
                tform = maskloc * bd.Location((0, 0, zfloor)) * bd.Rotation(0, 0, 45)
                children.append(tform * model)
        if name == "vacpcb":
            model.color = "green"
            zfloor = -nomsit+posz
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
            pcbol = bd.ExportDXF()
            pcbol.add_layer("outline")
            pcbol.add_shape(model.faces().sort_by(sort_by=bd.Axis.Z)[-1], layer="outline")
            pcbol.write( Path(__file__).parent / "vacpcb_outline.dxf")
        if name == "vacpush":
            model.color = "black"
            zfloor = -nomsit+posz+pin_pcb_z
            tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)
        if name == "fitting":
            zfloor = -topvacz-nomsit-basez+5.9
            tform = bd.Pos(crad-fitting_holemov, 0, zfloor) * bd.Rotation(-90, 0, 0) * bd.Rotation(0, 180, 0)

            #zfloor = -topvacz-nomsit-basez/2
            #tform = bd.Pos(0, 0, zfloor)
            children.append(tform * model)


# use the generated parts
#children.append(bp.part)

asy = bd.Compound(label=project_name, children=children)
print("done assembling geometry")


# %% draw
print("drawing...")
if "show_object" in locals():
    #set_port(3939)
    show_object(asy, clear=True)
print("done drawing")

# %% export brep
print("exporting brep...")
bd.export_brep(asy, "asy.brp")
print("done exporting brep")

# %% export step
print("exporting step...")
bd.export_step(asy, "asy.step")
print("done exporting step")


# %%
