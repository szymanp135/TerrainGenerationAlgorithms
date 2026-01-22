from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import numpy as np
import noise

app = Ursina()

window.color = color.rgb(135, 206, 235)
camera.fov = 90

CHUNK_SIZE = 128
SCALE = 1.0

def get_fractal_height(x, z, octaves, persistence, lacunarity, scale_factor, seed):
    return noise.pnoise2(x * scale_factor, z * scale_factor,
                         octaves=octaves, persistence=persistence, lacunarity=lacunarity,
                         repeatx=1024, repeaty=1024, base=seed)

def generate_terrain_data(width, depth):
    x_coords = np.linspace(0, width, width)
    z_coords = np.linspace(0, depth, depth)

    heights = np.zeros((width, depth))
    colors = np.zeros((width, depth, 3))

    seed = 2137

    mountains_params = {'octaves': 6, 'persistence': 0.6, 'lacunarity': 2.2, 'scale': 0.035, 'height_mult': 35}
    plains_params = {'octaves': 3, 'persistence': 0.3, 'lacunarity': 2.0, 'scale': 0.015, 'height_mult': 4}

    print("generating terrain")

    for i in range(width):
        for j in range(depth):
            rx = i
            rz = j

            # biome mask
            biome_val = noise.pnoise2(rx * 0.015, rz * 0.015, octaves=2, base=seed)
            biome_blend = clamp((biome_val + 0.4) * 1.5, 0, 1)

            # height
            h_mount = get_fractal_height(rx, rz, mountains_params['octaves'], mountains_params['persistence'],
                                         mountains_params['lacunarity'], mountains_params['scale'], seed)
            h_plain = get_fractal_height(rx, rz, plains_params['octaves'], plains_params['persistence'],
                                         plains_params['lacunarity'], plains_params['scale'], seed + 1)

            final_h_raw = (h_mount * biome_blend) + (h_plain * (1 - biome_blend))
            final_amp = (mountains_params['height_mult'] * biome_blend) + (plains_params['height_mult'] * (1 - biome_blend))
            final_h = final_h_raw * final_amp
            heights[i][j] = final_h

            # colors
            texture_noise = noise.pnoise2(rx * 0.2, rz * 0.2, octaves=4, persistence=0.6, lacunarity=2.5, base=seed + 10)
            tex_factor = (texture_noise + 1) / 2.0
            tex_factor = 1 / (1 + np.exp(-10 * (texture_noise)))

            c_plain_sand = Vec3(0.23, 0.71, 0.1)
            c_plain_grass = Vec3(0.25, 0.55, 0.1)

            plains_base_mix = lerp(c_plain_grass, c_plain_sand, clamp(tex_factor + (final_h_raw * -0.5), 0, 1))

            c_rock_dark = Vec3(0.25, 0.2, 0.2)
            c_rock_light = Vec3(0.5, 0.38, 0.38)
            c_snow = Vec3(0.95, 0.95, 1.0)

            rock_texture = lerp(c_rock_dark, c_rock_light, tex_factor)

            snow_threshold = clamp((final_h_raw - 0.25) * 4.0, 0, 1)
            mountain_col = lerp(rock_texture, c_snow, snow_threshold)

            final_col = lerp(plains_base_mix, mountain_col, biome_blend)

            colors[i][j] = final_col

    return heights, colors

def create_mesh_entity(height_map, color_map):
    w, d = height_map.shape
    vertices = []
    triangles = []
    vertex_colors = []
    uvs = []

    for z in range(d):
        for x in range(w):
            y = height_map[x][z]
            vertices.append(Vec3(x * SCALE, y, z * SCALE))
            c = color_map[x][z]
            vertex_colors.append(Color(c[0], c[1], c[2], 1))
            uvs.append((x/w, z/d))

    i = 0
    for z in range(d - 1):
        for x in range(w - 1):
            v00 = i
            v10 = i + 1
            v01 = i + w
            v11 = i + w + 1

            triangles.append(v00)
            triangles.append(v10)
            triangles.append(v01)
            triangles.append(v01)
            triangles.append(v10)
            triangles.append(v11)

            i += 1
        i += 1

    terrain_mesh = Mesh(
        vertices=vertices,
        triangles=triangles,
        colors=vertex_colors,
        uvs=uvs,
        static=True
    )
    terrain_mesh.generate_normals()
    return Entity(model=terrain_mesh, texture='white_cube')

h_map, c_map = generate_terrain_data(CHUNK_SIZE, CHUNK_SIZE)
terrain = create_mesh_entity(h_map, c_map)

Sky()
DirectionalLight(y=-10, z=50, rotation=(45, -45, 0), shadows=True)

class FreeCam(Entity):
    def __init__(self):
        super().__init__()
        self.camera_pivot = Entity()
        camera.parent = self.camera_pivot
        self.position = Vec3(0, 50, 0)
        self.speed = 30
        self.rotation_speed = 100
        mouse.locked = True

    def update(self):
        move_direction = Vec3(0, 0, 0)
        if held_keys['w']: move_direction += self.camera_pivot.forward
        if held_keys['s']: move_direction += self.camera_pivot.back
        if held_keys['a']: move_direction += self.camera_pivot.left
        if held_keys['d']: move_direction += self.camera_pivot.right
        if held_keys['e']: move_direction += Vec3(0,1,0)
        if held_keys['q']: move_direction += Vec3(0,-1,0)

        current_speed = self.speed * (3 if held_keys['shift'] else 1)
        self.position += move_direction * current_speed * time.dt

        self.camera_pivot.rotation_y += mouse.velocity[0] * self.rotation_speed
        self.camera_pivot.rotation_x -= mouse.velocity[1] * self.rotation_speed

        camera.world_position = self.position
        camera.world_rotation = self.camera_pivot.world_rotation

player = FreeCam()
Text(text='WASD: Move | Shift: Turbo | Mouse: Move Cam', position=(-0.85, 0.45), origin=(-0.5, 0.5))

app.run()
