"""Scene JSON format description for Gemini. Must match app/domain."""

FORMAT = """\
## Conventions
- Units are meters, Z axis up, front faces -Y, floor at z = 0, object centered at x = 0, y = 0.
- Rotation angles are in degrees. ids are lowercase without accents, for example "leg_front".
- Do not add fields outside this list. Fields with "=" are optional; the value after the equals sign is the default.

## Part
{"id", "label"="", "shape", "location"=[0,0,0], "rotation"=[0,0,0], "material"=null, "modifiers"=[], "cutter"=false, "primitive_reason"=""}

## Shape (centered at the part's origin unless noted otherwise)
- {"type":"loft","axis"="z","sections":[{"center":[x,y,z],"size":[a,b],"roundness"=2,"twist"=0},...],"smooth"=true,"segments"=40}
  Smoothly connects multiple cross-sections perpendicular to axis. size is [X,Y] when axis=z, [Y,Z] when axis=x, [X,Z] when axis=y. roundness: 2 = ellipse, 4 = rounded square, 10 = nearly rectangular. Use for bodies, tapered legs, handles, cushions.
- {"type":"sweep","profile":P,"path":[{"position":[x,y,z],"scale"=1},...],"closed"=false,"smooth"=true,"segments"=24}
  P is {"type":"circle","radius"} or {"type":"rect","size":[a,b],"roundness"=6} or {"type":"polygon","points":[[x,y],...]}. Use for tubes, curved frames, trims, cords.
- {"type":"lathe","profile":[[radius,z],...],"smooth"=true,"segments"=64}
  Revolved around Z. Use for bottles, glasses, turned legs, lamps.
- {"type":"extrude","points":[[x,y],...],"depth","smooth"=false}
  Extrudes a polygon in the XY plane along Z. Use rotation to stand it upright.
- {"type":"mesh","vertices":[[x,y,z],...],"faces":[[0,1,2,3],...]}
  Free-form coarse mesh, best paired with subdivision. The mesh must be closed.
- Primitives: {"type":"box","size":[x,y,z]}, {"type":"cylinder","radius","radius_top"=radius,"height","segments"=48}, {"type":"sphere","radius","segments"=48}, {"type":"torus","radius","tube_radius","segments"=64,"tube_segments"=20}

## Modifier (applied in list order)
- {"type":"bevel","width","segments"=3}
- {"type":"subdivision","levels"=2}
- {"type":"solidify","thickness"}
- {"type":"mirror","axes":["x"]}  mirrors across the origin of the whole model. A left and right leg need only one part plus mirror.
- {"type":"array","count","offset":[x,y,z]}
- {"type":"boolean","operation"="difference","target":"cutter_part_id"}  the target part must have "cutter": true.

## Material
{"id", "color":"#rrggbb", "roughness"=0.5, "metallic"=0, "transmission"=0, "emission"=0}
"""
