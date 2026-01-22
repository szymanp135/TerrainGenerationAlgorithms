import numpy as np
import matplotlib.pyplot as plt

def recursive_hvfif(size, hidden_map):
    grid = np.zeros((size, size))
    grid[0, 0] = 0.5; grid[0, size-1] = 0.5
    grid[size-1, 0] = 0.5; grid[size-1, size-1] = 0.5

    step = size - 1
    scale_base = 1.0

    H_smooth = 1.0
    H_rough = 0.1

    current_iter = 0

    while step > 1:
        half = step // 2

        def get_displacement(x, y, iteration):
            h_val = hidden_map[x, y]
            local_H = H_rough + (H_smooth - H_rough) * h_val
            current_scale = scale_base * (0.5 ** (local_H * iteration))
            return (np.random.rand() * 2 - 1) * current_scale

        # Diamond
        for x in range(0, size - 1, step):
            for y in range(0, size - 1, step):
                avg = (grid[x, y] + grid[x+step, y] +
                       grid[x, y+step] + grid[x+step, y+step]) / 4.0
                grid[x+half, y+half] = avg + get_displacement(x+half, y+half, current_iter)

        # Square
        for x in range(0, size, half):
            for y in range((x + half) % step, size, step):
                vals = []
                if x >= half: vals.append(grid[x-half, y])
                if x + half < size: vals.append(grid[x+half, y])
                if y >= half: vals.append(grid[x, y-half])
                if y + half < size: vals.append(grid[x, y+half])
                avg = sum(vals) / len(vals)
                grid[x, y] = avg + get_displacement(x, y, current_iter)

        step //= 2
        current_iter += 1

    return (grid - grid.min()) / (grid.max() - grid.min())

def save_map(data, filename):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap='terrain')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")

N = 257

# Hidden Variable Generation
x = np.linspace(0, 1, N)
y = np.linspace(0, 1, N)
X, Y = np.meshgrid(x, y)
hidden_gradient = X
hidden_flat = np.full((N, N), 0.5)
hidden_blobs = np.sin(X*10) * np.sin(Y*10) * 0.5 + 0.5

save_map(recursive_hvfif(N, hidden_flat), 'images/hvfif_low.png')
save_map(recursive_hvfif(N, hidden_gradient), 'images/hvfif_med.png')
save_map(recursive_hvfif(N, hidden_blobs), 'images/hvfif_high.png')
