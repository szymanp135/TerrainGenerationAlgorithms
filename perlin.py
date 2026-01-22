import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import zoom

def generate_noise_layer(shape, scale):
    small_shape = (shape[0] // scale, shape[1] // scale)
    if small_shape[0] < 2:
        small_shape = (2, 2)

    noise_small = np.random.uniform(0, 1, small_shape)
    zoom_factor = (shape[0] / small_shape[0], shape[1] / small_shape[1])
    noise_large = zoom(noise_small, zoom_factor, order=3)

    return noise_large[:shape[0], :shape[1]]

def fractal_noise(shape, octaves, persistence=0.5, lacunarity=2.0):
    terrain = np.zeros(shape)
    max_amp = 0

    amplitude = 1.0
    scale = 64

    for i in range(octaves):
        layer = generate_noise_layer(shape, int(scale))
        terrain += layer * amplitude

        max_amp += amplitude
        amplitude *= persistence
        scale = max(1, scale / lacunarity)

    return terrain / max_amp

def save_perlin(data, filename):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap='terrain')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")

N = 512
octaves = [1, 3, 7]

for o in octaves:
    h = fractal_noise((N,N), octaves=o)
    save_perlin(h, f'images/perlin_oct_{o}.png')
