"""A synthetic spectral-domain OCT camera and a depth estimator."""
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 1024
K = np.linspace(2*np.pi/0.90, 2*np.pi/0.80, N)  # rad/µm, uniform in k
DK = K[1] - K[0]
SOURCE = np.exp(-0.5*((K-K.mean())/0.19)**2)


def camera(depths, noise=3):
    # Square the summed electric fields to obtain camera intensity.
    field = 1 + sum(a*np.exp(2j*K*z) for a, z in zip((0.12, 0.075), depths))
    return 1000*SOURCE*abs(field)**2 + np.random.default_rng(23).normal(0, noise, N)


def reconstruct(signal, dk):
    # Subtract the separately known reference spectrum. Residual sample DC
    # and sample-sample interference are retained in the transform.
    return depth_profile(signal - 1000*SOURCE, dk)


def depth_profile(fringes, dk):
    magnitude = abs(np.fft.rfft(fringes*np.hanning(N)))
    depth = np.pi*np.fft.rfftfreq(N, d=dk)
    candidates = np.flatnonzero((magnitude[1:-1] > magnitude[:-2]) &
                                (magnitude[1:-1] > magnitude[2:])) + 1
    candidates = candidates[depth[candidates] > 20]
    peaks = candidates[np.argsort(magnitude[candidates])[-2:]]
    return depth, magnitude, np.sort(depth[peaks])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--calibration-error', type=float, default=0, help='assumed k-step error in percent (0 to 20)')
    args = parser.parse_args()
    if not 0 <= args.calibration_error <= 20:
        parser.error('use a calibration error between 0 and 20 percent')
    truth = [180, 425]
    signal = camera(truth)
    z, mag, peaks = reconstruct(signal, DK*(1+args.calibration_error/100))
    fig, axes = plt.subplots(3, 1, figsize=(9, 8), constrained_layout=True)
    for depth, color in zip(truth, ['#007777', '#aa5511']):
        axes[0].plot(K[:100], np.cos(2*K[:100]*depth), color=color, label=f'{depth} µm', lw=1.4)
    axes[0].legend(ncol=2)
    axes[0].set(xlabel='Wavenumber k (rad/µm), first 100 pixels', ylabel='Cosine (unitless)', title='1   A deeper reflector makes more cycles over the same spectral interval')
    axes[1].plot(K, signal, lw=.75, label='Camera')
    axes[1].plot(K, 1000*SOURCE, color='black', lw=1, label='Reference only')
    axes[1].legend()
    axes[1].set(xlabel='Wavenumber k (rad/µm), all 1024 pixels', ylabel='Digital counts', title='2   The line camera records both fringe patterns in one exposure')
    axes[2].plot(z, mag/mag.max(), color='#244575', label='FFT magnitude')
    for i, d in enumerate(truth):
        axes[2].axvline(d, color='#d87918', ls='--', label='True depth' if i==0 else None)
    axes[2].scatter(peaks,np.interp(peaks,z,mag/mag.max()),color='black',s=22,label='Detected')
    axes[2].set(xlim=(0,520),xlabel='One-way depth in air (µm)', ylabel='Relative amplitude',title=f'3   Recovered depths: {peaks[0]:.1f} and {peaks[1]:.1f} µm')
    axes[2].legend()
    fig.savefig('ascan.png', dpi=150)
    print('True depths (µm):', truth, '  Recovered (µm):', peaks.round(2))
    print('Depth bin (µm):', round(z[1],3))
if __name__ == '__main__':
    main()
