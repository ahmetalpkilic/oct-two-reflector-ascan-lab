"""Seeded read-noise stress test of the existing, unchanged peak detector."""
import json
import numpy as np
from lab import camera, reconstruct, DK, plt


def evaluate(noise, trials=200, seed=20261211):
    rng = np.random.default_rng(seed)
    truth = np.array([180., 425.])
    clean = camera(truth, noise=0)
    errors, assigned = [], []
    for _ in range(trials):
        # Independent Gaussian read noise on every pixel and every exposure.
        z, _, peaks = reconstruct(clean + rng.normal(0, noise, clean.size), DK)
        ok = len(peaks) == 2 and np.all(abs(peaks-truth) <= z[1])
        assigned.append(bool(ok))
        errors.append(float(peaks[1]-peaks[0]-245) if len(peaks)==2 else np.nan)
    errors = np.asarray(errors)
    assigned = np.asarray(assigned)
    return dict(noise_sd_counts=noise, trials=trials,
                assignment_failures=int((~assigned).sum()),
                gap_failures=int((~(np.abs(errors)<=z[1])).sum()),
                accepted=int((assigned & (np.abs(errors)<=z[1])).sum()),
                assigned_gap_rmse_um=float(np.sqrt(np.mean(errors[assigned]**2))) if assigned.any() else None)


def main():
    rows = [evaluate(n) for n in [0, 3, 30, 100, 300, 600, 1000]]
    with open('noise_sensitivity_results.json', 'w') as f:
        json.dump(rows, f, indent=2, allow_nan=False)
        f.write('\n')
    fig, ax = plt.subplots(figsize=(8,4), constrained_layout=True)
    x = [r['noise_sd_counts'] for r in rows]
    for key, label in [('assignment_failures','Wrong surface assignment'), ('gap_failures','Gap error > one bin')]:
        ax.plot(x, [100*r[key]/r['trials'] for r in rows], 'o-', label=label)
    ax.axhline(0, color='gray', ls=':', label='Ideal: zero failures')
    ax.set(xlabel='Independent pixel read-noise SD (counts)', ylabel='Failed exposures (%)',
           title='True surfaces: 180 / 425 µm; true air gap: 245 µm', ylim=(-3,103))
    ax.legend()
    fig.savefig('noise_sensitivity.png', dpi=150)
    print(json.dumps(rows, indent=2))

if __name__ == '__main__':
    main()
