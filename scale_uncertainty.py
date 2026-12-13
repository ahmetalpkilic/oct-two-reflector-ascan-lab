"""Shared calibration-scale error: repeatability cannot reveal a biased ruler."""
import json
import numpy as np
from lab import camera, reconstruct, DK, plt


def evaluate(scale_percent, trials=200):
    rng = np.random.default_rng(20261213)
    clean = camera([180, 425], noise=0)
    gaps = []
    for _ in range(trials):
        # One calibration is shared by all exposures; only read noise changes.
        _, _, peaks = reconstruct(clean+rng.normal(0, 30, clean.size),
                                  DK*(1+scale_percent/100))
        gaps.append(float(np.diff(peaks)[0]))
    return dict(scale_error_percent=float(scale_percent), exposures=trials,
                mean_gap_um=float(np.mean(gaps)),
                repeatability_sd_um=float(np.std(gaps, ddof=1)),
                bias_um=float(np.mean(gaps)-245))


def main():
    rows = [evaluate(e) for e in [-2, -1, -.5, 0, .5, 1, 2]]
    with open('scale_uncertainty_results.json', 'w') as f:
        json.dump(rows, f, indent=2, allow_nan=False)
        f.write('\n')
    fig, ax = plt.subplots(figsize=(8,4), constrained_layout=True)
    x = np.array([r['scale_error_percent'] for r in rows])
    ax.plot(x, [r['bias_um'] for r in rows], 'o-', label='200 exposures: mean error')
    ax.plot(x, 245/(1+x/100)-245, '--', label='Continuous-depth scale prediction')
    ax.axhline(0, color='black', ls=':', label='Ground truth gap: 245 µm')
    ax.axhspan(-3.596484375, 3.596484375, alpha=.12, label='Fixed nominal ± one-bin tolerance')
    ax.set(xlabel='Shared assumed k-step error (%)', ylabel='Gap error (µm)',
           title='A repeatable FFT peak can still give a biased air gap')
    ax.legend(fontsize=8)
    fig.savefig('scale_uncertainty.png', dpi=150)
    print(json.dumps(rows, indent=2))

if __name__ == '__main__':
    main()
