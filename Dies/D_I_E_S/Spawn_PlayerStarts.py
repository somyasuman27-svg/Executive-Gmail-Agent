import unreal

# ── COORDINATES AND SETTINGS ──
p1_name = "PlayerStart_01"
p1_pos = unreal.Vector(0.0, 0.0, 100.0)
p1_rot = unreal.Rotator(0.0, 0.0, 0.0)
p1_tag = "Player0"

p2_name = "PlayerStart_02"
p2_pos = unreal.Vector(0.0, 400.0, 100.0)
p2_rot = unreal.Rotator(0.0, 0.0, 0.0)
p2_tag = "Player1"

folder_name = "DIES_Obstacles"
actor_class = unreal.PlayerStart

def spawn_player_starts():
    with unreal.ScopedEditorTransaction("Spawn Player Starts"):
        
        # ── PLAYER 1 START ──
        p1_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(actor_class, p1_pos)
        if p1_actor:
            p1_actor.set_actor_label(p1_name)
            p1_actor.set_actor_location(p1_pos, False, False)
            p1_actor.set_actor_rotation(p1_rot, False)
            p1_actor.set_folder_path(folder_name)
            p1_actor.tags.append(p1_tag)
            unreal.log(f"Confirmation: Spawned {p1_name} at Position(X={p1_pos.x}, Y={p1_pos.y}, Z={p1_pos.z})")

        # ── PLAYER 2 START ──
        p2_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(actor_class, p2_pos)
        if p2_actor:
            p2_actor.set_actor_label(p2_name)
            p2_actor.set_actor_location(p2_pos, False, False)
            p2_actor.set_actor_rotation(p2_rot, False)
            p2_actor.set_folder_path(folder_name)
            p2_actor.tags.append(p2_tag)
            unreal.log(f"Confirmation: Spawned {p2_name} at Position(X={p2_pos.x}, Y={p2_pos.y}, Z={p2_pos.z})")

spawn_player_starts()
