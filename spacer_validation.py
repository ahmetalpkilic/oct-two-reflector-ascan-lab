"""Independent spacer calibration, followed by held-out gap validation."""
import json
import numpy as np
from lab import camera, reconstruct, DK, plt


def measured_gap(gap, scale_error=.02):
    # Keep the front interface at 180 µm; only the rear interface changes.
    _, _, peaks = reconstruct(camera([180, 180+gap], noise=0), DK*(1+scale_error))
    return float(np.diff(peaks)[0])


def evaluate(reference_error_um=0):
    # Fit one multiplicative factor using ONLY the independent 200 µm spacer.
    factor = (200+reference_error_um)/measured_gap(200)
    return [dict(truth_um=g, raw_um=measured_gap(g),
                 corrected_um=factor*measured_gap(g), factor=factor)
            for g in [125, 245, 325, 400]]


def main():
    rows = evaluate()
    with open('spacer_validation_results.json', 'w') as f:
        json.dump(rows, f, indent=2, allow_nan=False)
        f.write('\n')
    fig, ax = plt.subplots(figsize=(8,4), constrained_layout=True)
    truth = np.array([r['truth_um'] for r in rows])
    for key, label in [('raw_um','Assumed k-step +2%'), ('corrected_um','200 µm spacer correction')]:
        ax.plot(truth, [r[key]-r['truth_um'] for r in rows], 'o-', label=label)
    ax.axhline(0, color='black', ls=':', label='Ground truth: zero gap error')
    ax.axhspan(-3.596484375, 3.596484375, alpha=.12, label='Fixed ±3.60 µm acceptance')
    ax.set(xlabel='Held-out true air gap (µm)', ylabel='Recovered gap error (µm)',
           title='Does an independent spacer calibration transfer?')
    ax.legend(fontsize=8)
    fig.savefig('spacer_validation.png', dpi=150)
    print(json.dumps(rows, indent=2))

if __name__ == '__main__':
    main()
