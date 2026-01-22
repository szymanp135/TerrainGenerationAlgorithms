import numpy as np
import matplotlib.pyplot as plt

def diamond_square(N, roughness):
    size = N
    grid = np.zeros((size, size))

    grid[0, 0] = np.random.rand()
    grid[0, size-1] = np.random.rand()
    grid[size-1, 0] = np.random.rand()
    grid[size-1, size-1] = np.random.rand()

    step = size - 1
    h_scale = 1.0

    while step > 1:
        half = step // 2

        # Diamond
        for x in range(0, size - 1, step):
            for y in range(0, size - 1, step):
                avg = (grid[x, y] + grid[x+step, y] +
                       grid[x, y+step] + grid[x+step, y+step]) / 4.0
                grid[x+half, y+half] = avg + (np.random.rand()*2 - 1) * h_scale

        # Square
        for x in range(0, size, half):
            for y in range((x + half) % step, size, step):
                sum_val = 0
                count = 0

                if x >= half:
                    sum_val += grid[x-half, y]; count += 1
                if x + half < size:
                    sum_val += grid[x+half, y]; count += 1
                if y >= half:
                    sum_val += grid[x, y-half]; count += 1
                if y + half < size:
                    sum_val += grid[x, y+half]; count += 1

                grid[x, y] = sum_val / count + (np.random.rand()*2 - 1) * h_scale

        step //= 2
        h_scale *= roughness

    grid = (grid - grid.min()) / (grid.max() - grid.min())
    return grid

def save_map(data, filename):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap='gist_earth')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")

# roughness ~ 2^(-H)
# H=0.8 -> roughness ~ 0.57
# H=0.5 -> roughness ~ 0.7
# H=0.2 -> roughness ~ 0.87
params = [('ds_low.png', 0.57), ('ds_med.png', 0.7), ('ds_high.png', 0.87)]
N = 257

for fname, r in params:
    terrain = diamond_square(257, r)
    save_map(terrain, 'images/' + fname)
