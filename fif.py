import numpy as np
import matplotlib.pyplot as plt

def recursive_fif(size, s_factor):
    grid = np.zeros((size, size))
    grid[0, 0] = 0.5
    grid[0, size-1] = 0.5
    grid[size-1, 0] = 0.5
    grid[size-1, size-1] = 0.5

    step = size - 1
    current_scale = 1.0

    while step > 1:
        half = step // 2

        # Diamond
        for x in range(0, size - 1, step):
            for y in range(0, size - 1, step):
                avg = (grid[x, y] + grid[x+step, y] +
                       grid[x, y+step] + grid[x+step, y+step]) / 4.0
                grid[x+half, y+half] = avg + (np.random.rand()*2 - 1) * current_scale * s_factor

        # Square
        for x in range(0, size, half):
            for y in range((x + half) % step, size, step):
                vals = []
                if x >= half: vals.append(grid[x-half, y])
                if x + half < size: vals.append(grid[x+half, y])
                if y >= half: vals.append(grid[x, y-half])
                if y + half < size: vals.append(grid[x, y+half])

                avg = sum(vals) / len(vals)
                grid[x, y] = avg + (np.random.rand()*2 - 1) * current_scale * s_factor

        step //= 2
        current_scale *= s_factor

    return (grid - grid.min()) / (grid.max() - grid.min())

def save_map(data, filename):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap='terrain')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")

N = 257

save_map(recursive_fif(N, 0.4), 'images/fif_low.png')
save_map(recursive_fif(N, 0.6), 'images/fif_med.png')
save_map(recursive_fif(N, 0.9), 'images/fif_high.png')
