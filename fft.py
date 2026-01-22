import numpy as np
import matplotlib.pyplot as plt

def fft_terrain(width = 513, height = 513, beta=2.0, seed=0):
    np.random.seed(seed)

    # Gaussian noise in frequency domain
    real = np.random.normal(0, 1, (height, width))
    imag = np.random.normal(0, 1, (height, width))
    freq_noise = real + 1j * imag

    # Frequency grid
    ky = np.fft.fftfreq(height)[:, np.newaxis]
    kx = np.fft.fftfreq(width)[np.newaxis, :]
    k = np.sqrt(kx ** 2 + ky ** 2)
    k[0, 0] = 1

    # Power law filter (1/|k|^beta)
    filt = k ** (-beta / 2.0)
    freq_filtered = freq_noise * filt

    # Inverse FFT to get spatial domain
    terrain = np.fft.ifft2(freq_filtered).real

    return terrain

def save_color_map(data, filename):
    plt.figure(figsize=(4, 4))
    plt.imshow(data, cmap='gist_earth')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    print(f"Zapisano {filename}")


N = 512 + 1
h = N
save_color_map(fft_terrain(N, h, 10.0), 'images/fft_beta_3.0.png')
save_color_map(fft_terrain(N, h, 3.50), 'images/fft_beta_2.0.png')
save_color_map(fft_terrain(N, h, 1.50), 'images/fft_beta_1.0.png')
