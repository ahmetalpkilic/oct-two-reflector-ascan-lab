"""Bounded reference-error budget; no probabilistic accuracy claim."""
import json
import numpy as np
from spacer_validation import evaluate
from lab import plt

TOL = 3.596484375  # Fixed nominal depth-bin acceptance, µm.


def budget(bound_um=0.5):
    if not np.isfinite(bound_um) or bound_um < 0:
        raise ValueError('Reference bound must be finite and nonnegative')
    rows = []
    for r in evaluate():
        bias = r['corrected_um'] - r['truth_um']
        sensitivity = r['corrected_um']/200  # µm gap / µm certificate error
        worst = abs(bias) + sensitivity*bound_um
        rows.append(dict(truth_um=r['truth_um'], nominal_bias_um=bias,
                         worst_abs_error_um=worst, margin_um=TOL-worst,
                         max_reference_bound_um=max(0, (TOL-abs(bias))/sensitivity)))
    return rows


def main():
    rows = budget()
    with open('acceptance_margin_results.json', 'w') as f:
        json.dump(rows, f, indent=2, allow_nan=False)
        f.write('\n')
    fig, ax = plt.subplots(figsize=(8,4), constrained_layout=True)
    x = np.linspace(0, 1, 101)
    for i, r in enumerate(rows):
        ax.plot(x, [budget(b)[i]['margin_um'] for b in x], label=f"{r['truth_um']} µm true gap")
    ax.axhline(0, color='black', ls=':', label='Acceptance boundary')
    ax.axvline(.5, color='gray', ls='--', label='Example ±0.5 µm reference bound')
    ax.set(xlabel='Bound on reference certificate error (µm)', ylabel='Worst-case acceptance margin (µm)', title='Can nominal passing results survive reference error?')
    ax.legend(fontsize=8)
    fig.savefig('acceptance_margin.png', dpi=150)
    print(json.dumps(rows, indent=2))

if __name__ == '__main__':
    main()
