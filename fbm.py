import numpy as np
import matplotlib.pyplot as plt

def save_map(data, filename, cmap='terrain'):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap=cmap)
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")

def generate_fbm_pure(N, H):
    grid = np.zeros((N, N))
    step = N // 2
    level = 1
    while step > 0:
        scale = (0.5) ** (H * level)
        noise = np.random.normal(0, scale, (N // step + 1, N // step + 1))

        from scipy.ndimage import zoom
        temp_noise = zoom(noise, (step, step), order=1)[:N, :N]
        grid += temp_noise

        step //= 2
        level += 1

    return (grid - grid.min()) / (grid.max() - grid.min())

N = 512
H = [0.2, 0.5, 0.9]

for h in H:
    hmap = generate_fbm_pure(N, h)
    save_map(hmap, f'images/fbm_model_{h}.png')
