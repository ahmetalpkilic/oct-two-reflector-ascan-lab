"""Experiment 3: a bandwidth specification for two 10 µm-spaced interfaces."""
import numpy as np
from lab import plt

CENTER = 2 * np.pi / 0.850  # rad/µm, 850 nm in air
KGRID = CENTER + np.linspace(-1.6, 1.6, 2048, endpoint=False)
DEPTHS = (180., 190.)
BANDS = np.arange(10, 81)  # source intensity FWHM in wavelength, nm


def width_k(band_nm):
    # Choose the k-domain FWHM so its half-height wavelengths differ by band_nm.
    b = band_nm / 1000
    return b * CENTER**2 / (np.pi + np.sqrt(np.pi**2 + (b*CENTER/2)**2))


def profile(band_nm, surfaces=DEPTHS):
    q = KGRID - CENTER
    source = np.exp(-4*np.log(2)*(q/width_k(band_nm))**2)
    # Equal weak returns, with phases aligned at the center wavelength.
    field = 1 + sum(.05*np.exp(2j*q*z) for z in surfaces)
    fringe = source*(abs(field)**2 - 1)
    padded = 16*len(q)
    amplitude = abs(np.fft.rfft(fringe, n=padded))
    z = np.pi*np.fft.rfftfreq(padded, d=q[1]-q[0])
    roi = (z >= 165) & (z <= 205)
    return z[roi], amplitude[roi]/amplitude[roi].max()


def valley_dip(z, amplitude):
    # Accept one local maximum near each known interface (± half the gap).
    peaks = np.flatnonzero((amplitude[1:-1] > amplitude[:-2]) &
                            (amplitude[1:-1] >= amplitude[2:])) + 1
    pair = []
    for surface in DEPTHS:
        nearby = peaks[abs(z[peaks]-surface) < (DEPTHS[1]-DEPTHS[0])/2]
        if not len(nearby):
            return 0.
        pair.append(nearby[np.argmax(amplitude[nearby])])
    left, right = pair
    return 1 - amplitude[left:right+1].min()/min(amplitude[pair])


def main():
    dips = np.array([valley_dip(*profile(b)) for b in BANDS])
    first = BANDS[np.flatnonzero(dips >= .2)[0]]
    fig, (a,b) = plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    for band in (20, first-1, first, 65):
        z, amp = profile(band)
        a.plot(z,amp,label=f'{band} nm',ls='--' if band==first-1 else '-')
    for depth in DEPTHS:
        a.axvline(depth,color='0.5',ls=':',lw=1)
    a.set(xlim=(168,202),xlabel='Depth in air (µm)',ylabel='Normalized A-scan amplitude',
          title='Two surfaces 10 µm apart')
    a.legend(fontsize=9)
    b.plot(BANDS,100*dips,color='#007875')
    b.axhline(20,color='0.4',ls='--')
    b.scatter(first,100*dips[first-BANDS[0]],color='#aa4622',zorder=3)
    b.annotate(f'{first} nm · first pass',(first,100*dips[first-BANDS[0]]),
               xytext=(7,-18),textcoords='offset points')
    b.set(xlabel='Source bandwidth FWHM (nm)',ylabel='Valley dip below weaker peak (%)',
          title='Resolution criterion: at least a 20% dip')
    fig.savefig('bandwidth.png',dpi=160)
    print([(int(n),round(100*dips[n-BANDS[0]],2)) for n in (first-1,first)])
if __name__=='__main__':
    main()
