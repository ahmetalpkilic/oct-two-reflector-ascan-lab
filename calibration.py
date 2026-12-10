"""Measure one air gap with three pixel-to-wavenumber calibrations."""
import numpy as np
from lab import N, depth_profile, plt


def experiment(scale_error=0.05):
    # A reference line at each endpoint calibrates this linear-in-wavelength
    # spectrometer. The gap and the reflector positions never enter the fit.
    pixel = np.arange(N)
    wavelength = np.linspace(900., 800., N)  # nm, synthetic camera
    measured_k = 2000*np.pi/wavelength     # rad/µm
    source = np.exp(-0.5*((measured_k-measured_k[[0,-1]].mean())/.19)**2)
    field = 1 + .12*np.exp(2j*measured_k*180) + .075*np.exp(2j*measured_k*425)
    raw = 1000*source*abs(field)**2 + np.random.default_rng(23).normal(0, 3, N)
    fringe = raw - 1000*source

    line_fit_nm = np.interp(pixel, [0,N-1], [900.,800.])
    fitted_k = 2000*np.pi/line_fit_nm
    grid = np.linspace(fitted_k[0], fitted_k[-1], N)
    dk = grid[1]-grid[0]
    return {
        f'Wrong span (+{100*scale_error:g}%)': depth_profile(fringe, dk*(1+scale_error)),
        'Span corrected': depth_profile(fringe, dk),
        'Span + resampling': depth_profile(np.interp(grid, fitted_k, fringe), dk),
    }


def main():
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(11,4.5), constrained_layout=True,
                                   gridspec_kw={'width_ratios':[1.6,1]})
    rows = experiment()
    colors = ['#ad5326','#64738a','#007b77']
    for i, ((label,(depth, amplitude, peaks)),color) in enumerate(zip(rows.items(),colors)):
        ax.plot(depth,amplitude/amplitude.max(),color=color,label=label,lw=1.7)
        gap = peaks[1]-peaks[0]
        bars.scatter(gap,i,color=color,s=70)
        bars.annotate(f'{gap:.2f} µm',(gap,i),xytext=(0,10),textcoords='offset points',ha='center')
        print(f'{label:20} surfaces {peaks.round(2)} µm   gap {gap:.2f} µm')
    for z in [180,425]:
        ax.axvline(z,color='black',ls=':',lw=1)
    ax.set(xlim=(140,470),xlabel='Depth in air (µm)',ylabel='Normalized FFT magnitude',title='One exposure, three reconstructions')
    ax.legend(fontsize=9)
    bars.axvline(245,color='black',ls=':',label='True gap · 245 µm')
    bars.set(yticks=range(3),yticklabels=list(rows),ylim=(2.7,-.7),xlim=(227,250),xlabel='Peak-to-peak gap (µm)',title='Measured surface separation')
    bars.legend(loc='lower left',fontsize=9)
    fig.savefig('calibration.png',dpi=150)
if __name__=='__main__':
    main()
