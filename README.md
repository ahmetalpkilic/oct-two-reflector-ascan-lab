# Two mirrors, one camera spectrum
**Weekly case · Inspect an assembled lens stack.** An assembly engineer needs the air gap between two facing surfaces after the spacer is installed. Low-coherence interferometry can measure internal air gaps through a lens assembly. Here we isolate just those two surfaces at normal incidence. [Published lens-stack measurements](https://www.nature.com/articles/s41598-019-53369-x)

**Bench question:** Can we recover a synthetic 245 µm gap within one depth bin (3.60 µm)? Subtract the two detected surface positions: 424.39 − 179.82 ≈ **244.56 µm** (difference computed before rounding). The smaller peak near 245 µm comes from interference between those surfaces. In a real stack, use the expected interface order and an independently measured reference spacer to check the assignment and calibrate the scale.

**PhD student:** A camera pixel measures brightness. Where is depth hiding in that number?

**Professor:** Look across the whole row of pixels. Each samples a different color. Light from a deeper mirror travels farther, so its brightness oscillates faster across the row. Counting those oscillations gives distance.

![Two isolated fringes, their combined camera spectrum, and the recovered reflector depths](ascan.png)

**Predict before running:** Which mirror produces the tighter stripes in panel 1? Which peak should move if you move only that mirror?

```sh
sh run_demo.sh
```

Python 3.9–3.12 with venv and internet for setup. The script tests the reconstruction, prints both depths, and draws the three panels in `ascan.png`. Allow 30–45 minutes. Prerequisites are cosine waves and Python arrays. Learn to read an interferogram, convert a Fourier bin to depth and diagnose a scale error.

| Optics | Camera | Signal processing | Measurement |
|---|---|---|---|
| Reference field meets two weak reflections | 1024 spectral pixels, 800–900 nm | Subtract reference, taper edges, take FFT magnitude | Pick two strongest local peaks beyond 20 µm |

**PhD student:** How does an FFT bin become micrometres?

**Professor:** Let *z* be one-way depth from the reference plane in air. Light goes there and back, so its phase is 2*kz*, where *k* = 2π/λ. With pixel spacing Δ*k*, each new pixel advances the phase by 2*z*Δ*k*. FFT bin *m* advances by 2π*m/N* per pixel. Equate them to get **z = πm/(NΔk)**. An A-scan is this depth profile at one lateral position.

**PhD student:** The two mirrors can also interfere with each other. Why do we see two main peaks?

**Professor:** The bright reference beats with each weak mirror. The mirrors also beat with each other, producing a smaller peak at their 245 µm separation. Zoom panel 3 there. The two-peak rule assumes a strong reference and well-separated reflectors.

**Try a calibration mistake.** Run `sh run_demo.sh --calibration-error 5`. You have told the software the pixels are 5% farther apart in *k*. Both reported depths shrink by a factor of 1/1.05. Run the default again to restore the figure.

**Model.** Point-sampled pixels uniform in increasing *k*, positive depth away from the reference, air index 1. Reference field 1, sample amplitudes 0.12 and 0.075. Camera counts are 1000 times a Gaussian source envelope times the squared magnitude of the summed fields, plus seeded Gaussian read noise (3 counts SD). Exact reference-only background, no shot noise, dispersion or lateral blur. Measured depths should fall within half the native 3.60 µm bin of 180 and 425 µm. That bin spacing describes the depth grid. Peak width also depends on bandwidth and windowing. Hardware accuracy requires calibration.

**Exercises**

1. Count cycles in the first panel. Estimate the ratio of the two depths.
2. Move the deeper mirror to 375 µm. Predict all three nonzero interference peaks before running.
3. Halve the deeper mirror's field amplitude. Compare its peak height with the original.
4. Predict the error at 425 µm for a 10% calibration error and test it.

Next lab: what changes when the camera pixels are equally spaced in wavelength?

**Reading and credit.** The [OCTproZ processing guide](https://spectralcode.github.io/OCTproZ/site/processing.html) shows how a full instrument handles background removal, windowing and Fourier reconstruction. OCTproZ uses GPLv3 (DevKit MIT). All teaching code and figures here are original, with synthetic data.

Reviewed [OCTproZ revision 3984974f](https://github.com/spectralcode/OCTproZ/commit/3984974f089a73233e7d10338aa92c8e1acb96de) dated 2026-03-21.

## Experiment 2 · Calibrate the spectrometer

**PhD student:** Why does a 245 µm air gap read 232.92 µm?

**Professor:** The assumed wavenumber span is 5% too wide, so the depth ruler reads short. Two known wavelengths set its scale. Resampling at equal wavenumber intervals also sharpens the surface peaks.

![Same camera exposure processed with three calibrations](calibration.png)

Run `sh run_demo.sh` or, after setup, `.venv/bin/python calibration.py`. Dotted lines mark the simulated truth. The corrected gap is **244.56 µm**. In this example resampling narrows the peaks while leaving their brightest bins unchanged.

**Calibration assumption.** Pixel wavelength is linear from 900 to 800 nm. Two ideal reference lines therefore determine the full wavelength map independently of the sample. Convert each pixel with *k* = 2π/λ, interpolate its background-subtracted signal onto equal *k* steps, then use the same FFT as in Experiment 1. A real nonlinear wavelength map needs additional calibration lines and a check at held-out wavelengths.

## Experiment 3 · How wide a source for a 10 µm gap?

**PhD student:** How much bandwidth separates two equally reflective surfaces 10 µm apart?

**Professor:** At 850 nm, a broader spectrum makes each depth peak narrower. In this simulation, 37 nm is the first bandwidth tested that puts the valley at least 20% below both peaks.

![A-scans at four bandwidths and valley depth across a bandwidth sweep](bandwidth.png)

Run `sh run_demo.sh` or, after setup, `.venv/bin/python bandwidth.py`. The sweep uses 1 nm steps. At 20 nm the surfaces merge. At 36 nm the dip is 19.93%, and at 37 nm it reaches 23.33%.

**Design check.** For a Gaussian source intensity spectrum of wavenumber width Δk (full width at half maximum), its Fourier magnitude at round-trip displacement 2z is proportional to exp[−(Δk z)²/(4 ln 2)]. The single-surface amplitude peak therefore has width 4 ln 2/Δk, approximately 0.44 λ₀²/Δλ in air. The two-surface decision uses the measured valley.

**Assumptions.** Surfaces at 180 and 190 µm have equal field amplitudes and aligned phases at the center wavelength. The camera samples 2048 evenly spaced wavenumbers. Noise, dispersion and spectral calibration errors are zero. Zero padding interpolates the depth profile. Relative phase, noise and unequal returns can change the bandwidth needed in an instrument.
