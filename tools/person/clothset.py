"""Wool settings for Blender's cloth solver, calibrated with calib_cloth.py (droop of a short overhang, stretch of a 1 m strip).
Blender stops its solve at 1 % of the largest force. If tension is much more than about 70-150 times the vertex mass, contact forces drown out
gravity and the cloth floats and creeps upwards. Keep tension low and mass high: median stretch is still under 1 %."""
def settings(ob, h, quality=None, selfcol=True, sew=False):
    cm = ob.modifiers.new("Cloth", "CLOTH"); s = cm.settings; t = {.024: 40, .012: 20, .006: 12}[h]; bend = {.024: 20, .012: 14, .006: 12}[h]
    s.quality = quality or {.024: 8, .012: 8, .006: 10}[h]; s.mass = .3*(h/.012)**2; s.air_damping = .05*s.mass; s.time_scale = 1
    s.bending_model = 'ANGULAR'; s.tension_stiffness = t; s.compression_stiffness = t; s.shear_stiffness = t*.1; s.bending_stiffness = bend; s.bending_stiffness_max = bend
    s.tension_damping = 3; s.compression_damping = 3; s.shear_damping = 1; s.bending_damping = .2
    c = cm.collision_settings; c.use_collision = True; c.collision_quality = 5; c.distance_min = .003; c.use_self_collision = selfcol; c.self_distance_min = .0025; c.self_friction = 1; c.damping = .1
    return cm
