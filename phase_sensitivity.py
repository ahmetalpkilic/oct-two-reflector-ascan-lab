"""Sensitivity check within lab 4: constant relative scattering phase, radians."""
import json
import numpy as np
from lateral import scan, measure, plt


def accepted(result):
    separation = result['feature_separation_um']
    return (separation is not None and abs(separation-12.) <= .5
            and result['valley_dip'] >= .2)


def main():
    phases = np.linspace(0, 2*np.pi, 37)  # inclusive periodic endpoint
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    report = {}
    for col, (label, beta) in enumerate([('Uncorrected', 3.), ('Ideal correction', 0.)]):
        rows = [dict(phase_rad=float(p), **measure(beta, p)) for p in phases]
        report[label] = rows
        for phase in (0., np.pi/2, np.pi):
            x, z, b = scan(beta, phase)
            line = b[np.argmin(abs(z-425))]
            axes[0,col].plot(x, line/line.max(), label=f'φ = {phase/np.pi:g}π')
        for pos in (-6, 6): axes[0,col].axvline(pos, color='.5', ls=':')
        axes[0,col].set(xlim=(-25,25), xlabel='Scan position (µm)',
                        ylabel='Normalized amplitude', title=label+'; truth x = ±6 µm')
        axes[0,col].legend()
        separation = [r['feature_separation_um'] for r in rows]
        axes[1,0].plot(np.degrees(phases), separation, '.-', label=label)
        axes[1,1].plot(np.degrees(phases), [100*r['valley_dip'] for r in rows], '.-', label=label)
        print(label, 'passes', sum(accepted(r) for r in rows[:-1]), '/ 36 distinct phases')
    axes[1,0].axhspan(11.5,12.5,color='green',alpha=.15,label='Truth 12 ± 0.5 µm')
    axes[1,0].set(xlabel='Relative phase (degrees)', ylabel='Recovered separation (µm)',title='Missing pairs leave gaps')
    axes[1,1].axhline(20,color='.5',ls=':',label='20% threshold')
    axes[1,1].set(xlabel='Relative phase (degrees)', ylabel='Valley dip (%)',title='Zero assigned when no pair is found')
    for ax in axes[1]: ax.legend()
    fig.savefig('phase_sensitivity.png',dpi=160)
    with open('phase_sensitivity_results.json','w') as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write('\n')

if __name__ == '__main__': main()
