"""Lab 4: scalar 1-D confocal pupil and spectral-camera B-scans (µm)."""
import argparse
import json
import numpy as np
from lab import K, SOURCE, N, DK, plt

DX = .25
X = (np.arange(2048)-1024)*DX
WAVELENGTH = .850
SIGMA_NA = .04
FEATURES = (-6., 6.)


def pupil_response(defocus):
    """Return complex confocal amplitude h(x)^2, fixed pupil power."""
    frequency = np.fft.fftfreq(len(X), d=DX)  # cycles/µm
    u = WAVELENGTH*frequency/SIGMA_NA
    pupil = np.exp(-u*u/2)*np.exp(1j*defocus*u*u/2)
    h = np.fft.fftshift(np.fft.ifft(pupil))
    # Fixed normalization: do not hide the aberrated peak signal loss.
    ideal_peak = np.exp(-u*u/2).mean()
    return (h/ideal_peak)**2


def fwhm(x, y):
    """Interpolate half-height crossings around a single central lobe."""
    peak = np.argmax(y)
    half = y[peak]/2
    left = np.flatnonzero(y[:peak] < half)[-1]
    right = peak + np.flatnonzero(y[peak:] < half)[0]
    l = np.interp(half, y[left:left+2], x[left:left+2])
    r = np.interp(half, y[right-1:right+1][::-1], x[right-1:right+1][::-1])
    return float(r-l)


def scan(defocus, relative_phase=0.):
    response = pupil_response(defocus)
    # Two localized weak returns on the existing 425 µm interface.
    weights = sum(np.exp(1j*relative_phase*j)*np.roll(response, int(position/DX))
                  for j, position in enumerate(FEATURES))
    roi = abs(X) <= 40
    x, weights = X[roi], weights[roi]
    field = (1 + .12*np.exp(2j*K[None,:]*180) +
             .075*weights[:,None]*np.exp(2j*K[None,:]*425))
    counts = 1000*SOURCE[None,:]*abs(field)**2
    fringes = counts-1000*SOURCE[None,:]
    bscan = abs(np.fft.rfft(fringes*np.hanning(N), axis=1)).T
    z = np.pi*np.fft.rfftfreq(N, d=DK)
    return x, z, bscan


def measure(defocus, relative_phase=0.):
    x,z,b = scan(defocus, relative_phase)
    line = b[np.argmin(abs(z-425))]
    # Require two distinct local maxima within ±3 µm of the targets.
    peaks = np.flatnonzero((line[1:-1]>line[:-2]) & (line[1:-1]>=line[2:]))+1
    pair = [peaks[abs(x[peaks]-p)<3] for p in FEATURES]
    dip, separation = 0., None
    if all(len(p) for p in pair):
        a,c = [p[np.argmax(line[p])] for p in pair]
        dip = float(1-line[a:c+1].min()/min(line[a],line[c]))
        separation = float(x[c]-x[a])
    return dict(lateral_amplitude_fwhm_um=fwhm(X,abs(pupil_response(defocus))),
                feature_separation_um=separation, valley_dip=dip,
                isolated_axial_fwhm_um=fwhm(z,b[:,0]))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--defocus',type=float,default=3.,help='quadratic pupil phase coefficient, 0–5')
    args=parser.parse_args()
    if not np.isfinite(args.defocus) or not 0<=args.defocus<=5:
        parser.error('defocus must be finite and between 0 and 5')
    cases=[('Uncorrected',args.defocus),('Ideal correction',0.)]
    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    common_max=max(scan(beta)[2].max() for _,beta in cases)
    for ax,(label,beta) in zip(axes[0],cases):
        x,z,b=scan(beta)
        im=ax.pcolormesh(x,z,b/common_max,vmin=0,vmax=1,shading='auto',cmap='magma')
        ax.scatter(FEATURES,[425,425],marker='+',color='cyan',label='True localized returns')
        ax.axhline(180,color='cyan',ls=':',label='True upper surface')
        ax.set(ylim=(450,155),xlabel='Scan position (µm)',ylabel='Depth in air (µm)',title=label)
        ax.legend(fontsize=8)
        axes[1,0].plot(X,abs(pupil_response(beta)),label=label)
        line=b[np.argmin(abs(z-425))]
        axes[1,1].plot(x,line/line.max(),label=label)
    fig.colorbar(im,ax=axes[0],label='FFT amplitude / common maximum')
    axes[1,0].set(xlim=(-30,30),xlabel='Lateral displacement (µm)',ylabel='Confocal amplitude',title='Point response: fixed pupil power')
    axes[1,1].set(xlim=(-25,25),xlabel='Scan position (µm)',ylabel='Normalized amplitude at 425 µm',title='Can we separate two returns 12 µm apart?')
    for p in FEATURES: axes[1,1].axvline(p,color='0.5',ls=':')
    for ax in axes[1]: ax.legend()
    fig.savefig('lateral.png',dpi=160)
    report={label:measure(beta) for label,beta in cases}
    with open('lateral_results.json','w') as f: json.dump(report,f,indent=2,allow_nan=False); f.write('\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
