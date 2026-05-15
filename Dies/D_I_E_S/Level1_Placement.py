import unreal
import random

# ── ASSET PATHS ──
cube_mesh_path = "/Engine/BasicShapes/Cube.Cube"
cone_mesh_path = "/Engine/BasicShapes/Cone.Cone"
sphere_mesh_path = "/Engine/BasicShapes/Sphere.Sphere"
base_material_path = "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"

# Use the correct C++ class
actor_class = unreal.DIESObstacle
folder_name = "DIES_Obstacles"

placed_locations = []

def get_asset(path):
    return unreal.EditorAssetLibrary.load_asset(path)

def set_actor_material_color(actor, color_vec):
    mesh_comp = actor.mesh_component
    if not mesh_comp:
        return
    mat = get_asset(base_material_path)
    if mat:
        mid = mesh_comp.create_dynamic_material_instance(0, mat)
        if mid:
            mid.set_vector_parameter_value("Color", color_vec)
            mid.set_vector_parameter_value("BaseColor", color_vec)

def is_valid_location(new_loc):
    for loc in placed_locations:
        if new_loc.distance(loc) < 400.0:
            return False
    return True

def get_random_valid_location(min_x, max_x, min_y, max_y, z_pos):
    max_attempts = 1000
    for _ in range(max_attempts):
        x = random.uniform(min_x, max_x)
        y = random.uniform(min_y, max_y)
        loc = unreal.Vector(x, y, z_pos)
        if is_valid_location(loc):
            placed_locations.append(loc)
            return loc
    # Fallback if too crowded
    loc = unreal.Vector(random.uniform(min_x, max_x), random.uniform(min_y, max_y), z_pos)
    placed_locations.append(loc)
    return loc

def spawn_obstacle(name, location, scale, mesh_asset, color, obstacle_type=unreal.EObstacleType.STATIC_SPIKE):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(actor_class, location)
    if actor:
        actor.set_actor_label(name)
        actor.set_actor_scale3d(scale)
        actor.set_folder_path(folder_name)
        
        # Set C++ property
        actor.set_editor_property("ObstacleType", obstacle_type)
            
        mesh_comp = actor.mesh_component
        if mesh_comp:
            mesh_comp.set_static_mesh(mesh_asset)
            
        set_actor_material_color(actor, color)
        
        unreal.log(f"Spawned {name} (Type: {obstacle_type}) at {location.x:.1f}, {location.y:.1f}, {location.z:.1f}")
    return actor

def spawn_level_elements():
    cube_asset = get_asset(cube_mesh_path)
    cone_asset = get_asset(cone_mesh_path)
    sphere_asset = get_asset(sphere_mesh_path)
    
    if not cube_asset or not cone_asset or not sphere_asset:
        unreal.log_error("Could not load basic shapes.")
        return

    with unreal.ScopedEditorTransaction("Spawn Level 1 Obstacles"):
        # SPIKE TRAPS (8 total)
        for i in range(8):
            name = f"Spike_{i+1:02d}"
            loc = get_random_valid_location(0.0, 12000.0, -100.0, 100.0, 25.0)
            spawn_obstacle(
                name=name,
                location=loc,
                scale=unreal.Vector(0.5, 0.5, 1.0),
                mesh_asset=cone_asset,
                color=unreal.LinearColor(1.0, 0.0, 0.0, 1.0),
                obstacle_type=unreal.EObstacleType.STATIC_SPIKE
            )

        # HIDDEN TRAP PLATFORMS (6 total)
        for i in range(6):
            name = f"HiddenTrap_{i+1:02d}"
            loc = get_random_valid_location(800.0, 12000.0, 0.0, 0.0, 0.0)
            spawn_obstacle(
                name=name,
                location=loc,
                scale=unreal.Vector(5.0, 2.0, 0.5),
                mesh_asset=cube_asset,
                color=unreal.LinearColor(1.0, 1.0, 0.0, 1.0),
                obstacle_type=unreal.EObstacleType.HIDDEN_TRAP
            )

        # MOVING PLATFORMS (5 total)
        for i in range(5):
            name = f"MovingPlatform_{i+1:02d}"
            loc = get_random_valid_location(1000.0, 12000.0, 0.0, 0.0, 0.0)
            spawn_obstacle(
                name=name,
                location=loc,
                scale=unreal.Vector(5.0, 2.0, 0.5),
                mesh_asset=cube_asset,
                color=unreal.LinearColor(0.0, 0.0, 1.0, 1.0),
                obstacle_type=unreal.EObstacleType.MOVING_PLATFORM
            )

        # CHECKPOINT (1 total at the end)
        checkpoint_loc = unreal.Vector(13000.0, 0.0, 150.0)
        spawn_obstacle(
            name="Checkpoint_01",
            location=checkpoint_loc,
            scale=unreal.Vector(1.5, 1.5, 3.0),
            mesh_asset=sphere_asset,
            color=unreal.LinearColor(0.0, 1.0, 0.0, 1.0),
            obstacle_type=unreal.EObstacleType.STATIC_SPIKE # Default
        )

spawn_level_elements()
