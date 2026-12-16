# Two mirrors, one camera spectrum

**Weekly synthesis published December 16:** [Results, acceptance decision and limitations](WEEKLY_REPORT.md).

**Weekly investigation released December 16:** [Results, engineering decision and limitations](WEEKLY_REPORT.md).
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

## Experiment 4 · Separate nearby features on the lower surface

**Practical question:** Can a scanning probe distinguish two small reflective sites 12 µm apart on the lower interface of the same 245 µm air gap? This is a controlled lateral-resolution target for the assembly inspection case, not a claim that every lens has such features.

**Predict first:** Will correcting a defocused pupil narrow the depth peaks, the lateral spot, or both?

**PhD student:** If OCT already resolves the two surfaces in depth, why can two marks on one surface merge?

**Professor:** Depth comes from spectral fringe frequency. Sideways position comes from where the focused beam lands. A blurred beam mixes nearby marks even when the depth ruler is correct. Correcting the pupil sharpens the sideways measurement; it does not add source bandwidth.

![Common-scale B-scans, point responses and lateral feature profiles; cyan marks and dotted lines show ground truth](lateral.png)

**30–60 minutes.** Prerequisites: experiments 1–3, complex amplitudes and Fourier transforms. Objectives: derive a pupil-to-spot scale, measure a lateral amplitude FWHM, and distinguish feature separation from axial coherence resolution. After initial setup with `sh run_demo.sh`, independently run `.venv/bin/python lateral.py`. Change one knob with `.venv/bin/python lateral.py --defocus 1`; restore the default before comparing the checked-in figure. Results are saved in `lateral_results.json`.

| Optical design | Sensor acquisition | Signal processing | Mathematical validation |
|---|---|---|---|
| Gaussian pupil; quadratic phase coefficient β | One 1024-pixel spectrum per 0.25 µm lateral step, 321 positions | Background subtraction, Hann taper, depth FFT; slice at 425 µm | Analytic spot FWHM; measured feature separation and valley dip |

**Derivation and conventions.** Let spatial frequency *f* have units cycles/µm, λ₀ = 0.850 µm and σNA = 0.04 be the Gaussian pupil's angular-amplitude scale (not a hard aperture NA). Set *u* = λ₀f/σNA and pupil *P* = exp(−u²/2) exp(iβu²/2). The one-way field is *h* = inverse Fourier transform of *P*. A reciprocal confocal point scatterer has complex return proportional to *h²*. Its magnitude is |h|², giving lateral **amplitude FWHM = λ₀√[ln(2)(1+β²)]/(πσNA)**. This convention differs from the width of detected OCT intensity |h²|². Ideal correction applies the exact opposite phase, setting β to zero while preserving pupil amplitude and input power.

**Annotated core code.** `pupil_response` performs the pupil FFT with a fixed ideal-peak normalization; aberrated signal loss stays visible. `scan` translates that complex response to two sites at x = ±6 µm on the 425 µm interface and adds the uniform 180 µm interface. It sums fields before squaring into camera counts, retaining sample-sample interference. `measure` requires local maxima within ±3 µm of both known target positions; a missing pair receives zero dip and null separation. This truth-assisted acceptance test is not a blind feature detector. Pass requires a valley at least 20% below the weaker peak AND separation within 0.5 µm of the 12 µm truth. The positional requirement matters: coherent interference can produce misleading dips.

**Expected results.** At β = 3, the lateral amplitude FWHM is **17.81 µm**, versus **5.63 µm** after ideal correction. The uncorrected profile has a spurious central peak plus two side lobes. Selecting the side lobes near the expected sites gives a 40.16% dip but reports **17.0 µm** separation: a false apparent resolution. Correction reports **12.0 µm**, with a 91.41% dip. The isolated axial FWHM stays **9.42 µm** in both cases. A valley alone is insufficient evidence of accurate feature recovery.

**Sampling and limitations.** The pupil uses 2048 Fourier samples with 0.25 µm image spacing (512 µm periodic extent); only the central ±40 µm is scanned. The spectral camera and 1000-count reference scale are inherited from experiment 1: uniform k spanning 800–900 nm. This experiment sets read and shot noise to zero; no saturation, finite pixel integration, timing, dispersion, or wavelength calibration error. A 1-D scalar, separable, center-wavelength pupil is held fixed over wavelength and depth; this omits chromatic aberration and depth of focus. Both sites have equal phase and amplitude; coherent cancellation can affect other targets. The uniform upper surface is an ideal calibration reference. A real AO system needs wavefront estimation, finite actuators and feedback; none is simulated. Correction here is a known-pupil optical upper bound, not a demonstrated reconstruction algorithm or instrument accuracy.

**Exercises**

1. Predict the FWHM ratio for β = 1 versus β = 0, then measure it in µm.
2. With β = 3, explain why brighter exposure alone cannot restore the ideal spot width.
3. Reduce site separation to 8 µm in `FEATURES`. Does the 20% criterion still pass after correction?
4. Explain why zero padding or denser scan steps do not remove pupil aberration.
5. Propose a real target and a held-out measurement to test the assumed pupil correction.

**Reading and attribution.** [OCT principles](https://www.ncbi.nlm.nih.gov/books/NBK554044/) explains axial versus lateral resolution. Reviewed active optical propagation project [prysm at 5008f47803af6ff69eed474fca049456076e4a7d](https://github.com/brandondube/prysm/commit/5008f47803af6ff69eed474fca049456076e4a7d) (commit dated July 26, 2026); inspected its [MIT license](https://github.com/brandondube/prysm/blob/5008f47803af6ff69eed474fca049456076e4a7d/LICENSE.md) on Dec 10, 2026. No upstream code or data copied. The original OCTproZ review above remains the spectral-processing reference.

## Weekly case milestones

Case start: **Dec 10, 2026, America/Los_Angeles**. One repository for Dec 10–16; these four independently runnable experiments form the bounded OCT series. Early repeated runs completed the experimental sequence on the first local day. Remaining daily work should validate sensitivity and consolidate this case, rather than start another application early. The [weekly figure-led synthesis](WEEKLY_REPORT.md) was released **Dec 16**, with results, best-supported approach, limitations and a professor answer.

Failure mechanisms explored: wrong k scale, nonuniform k sampling, insufficient bandwidth, and lateral pupil aberration. Candidate remedies: wavelength calibration, k-linearization, a broader source and ideal pupil correction. Primary acceptance remains recovery of the 245 µm gap within one native 3.60 µm depth bin; the 10 µm bandwidth stress test and 12 µm lateral target are explicit variations of the layered sample.

After this weekly case: phase-shifting step-height metrology (2–4 lessons, quantify phase-step miscalibration); then AR/VR pupil position and eyebox (2–4 lessons, visibility map); then a diffractive classifier versus a digital baseline under noise and alignment errors (2–4 lessons). Prior interferometry and vision projects are prerequisites. This bounded weekly curriculum supersedes older next-topic plans.

## Lab 4 sensitivity update · Does relative phase fool the separation test?

**Predict first:** If the two returns oppose each other in phase, does a darker valley prove that the beam became narrower?

**PhD student:** Can the same two sites look more separated without changing the optics?

**Professor:** Yes. Waves can cancel between the sites, making a deep valley. The beam width has not changed. Check the recovered positions against known marks as well as checking the valley.

![Phase-dependent profiles with true positions, recovered separation and valley thresholds](phase_sensitivity.png)

This is a sensitivity exercise within lab 4, using the same surfaces and target. After setup, run `.venv/bin/python phase_sensitivity.py`; `sh run_demo.sh` also includes it. Allow 30 minutes with the exercises. Objective: distinguish interference contrast from reliable position recovery. Prerequisites and all camera parameters are those of lab 4.

| Optical design | Sensor acquisition | Signal processing | Mathematical validation |
|---|---|---|---|
| Fixed pupil, vary relative return phase φ | Same noiseless 1024-pixel spectra and 0.25 µm scan | Sum complex returns before camera intensity and FFT | Periodicity, midpoint cancellation, truth-assisted separation |

**One knob:** phase φ of the right-hand site's scattering amplitude, in radians. In `phase_sensitivity.py`, change the displayed phase values or sweep spacing; keep the sample positions and pupil fixed. For complex point responses a and b, the returned field is a + exp(iφ)b and its squared magnitude is |a|² + |b|² + 2 Re[a* b exp(iφ)]. At the midpoint of this symmetric target a = b, so φ = π cancels the lower-surface return. This is a constant scattering phase, not a physical depth shift: a depth shift would change phase with k.

**Core code:** `scan(beta, relative_phase)` multiplies only the right site's complex response by exp(iφ) before constructing the interferogram. The default φ = 0 preserves the original lab. `accepted` requires both the 20% valley and 12 ± 0.5 µm separation criteria. The sweep includes 0–360° in 10° steps; 360° is the repeated endpoint and is excluded from pass counts. Missing pairs are recorded as null separation and zero dip, not as measured zero separation. The figure normalizes each displayed profile independently; it compares shape, not photon throughput.

**Expected results:** Ideal correction passes at all 36 distinct sampled phases; uncorrected passes at 0 of 36. This is a deterministic grid count, not a probability estimate.

**Validation and limits:** Tests verify 2π periodicity through the full camera/FFT chain, near-zero lower-surface midpoint signal at π, and corrected feature recovery across a phase grid. The spot remains 17.81 µm wide uncorrected and 5.63 µm corrected regardless of target phase. These finite phase sweeps do not establish a guarantee over every phase, noise level or target. Equal reflectivity, known target positions, noiseless acquisition, fixed scalar pupil and perfect correction remain assumptions. The result is simulated recovery, not instrument accuracy. Original code; the same pinned prysm/MIT and OCTproZ reviews above apply, with no additional upstream code imported.

**Exercises**

1. Compare φ = 0 and π: measure separation in µm and valley dip in percent; explain why they measure different properties.
2. Halve the phase step to 5°. Does the pass count proportion change? Exclude the repeated endpoint.
3. Keep the pupil fixed and derive why relative phase cannot change its isolated point-response FWHM.
4. Explain why unequal return amplitudes prevent exact midpoint cancellation at π.

## Daily validation · Can noise select the wrong interfaces?

**Predict:** Does a plausible gap guarantee that the correct two surfaces were found?

![Noise sweep with true surface depths and air gap](noise_sensitivity.png)

**PhD student:** Why count assignment failures separately from gap errors?

**Professor:** Two wrong positions can accidentally have the right separation. Check both positions against known surfaces in a simulation. On an instrument, a calibrated spacer and interface-order checks must supply that independent evidence.

Run `.venv/bin/python noise_sensitivity.py` after setup, or `sh run_demo.sh` for the complete case. This 30-minute extension uses the original layered sample and detector; change only the read-noise SD in counts. Prerequisites: lab 1 and RMS error. Objective: distinguish precision among successful detections from failure to identify the surfaces.

| Optical design | Sensor acquisition | Processing | Validation |
|---|---|---|---|
| Fixed 180/425 µm surfaces and reference | 1024 pixels; independent Gaussian read noise | Original strongest-two-peaks FFT rule | Count wrong assignments and gap failures separately |

For pixel j, I_j = I_clean,j + ε_j, with independent ε_j of mean zero and SD σ counts. After taper w_j, the noise Fourier coefficient has expected squared magnitude σ² Σ_j w_j². Coherent fringe amplitude grows with the number of illuminated pixels, while noise amplitude grows with its square root; eventually random peaks beat the weak surface. This expectation does not specify the probability of selecting the correct peak.

The annotated acquisition loop in `noise_sensitivity.py` uses seed 20261211 and 200 exposures per level. Identical standardized noise realizations are reused across levels for paired comparisons. Assignment passes only if both sorted depths are within one native bin (3.60 µm) of truth. Gap passes if its absolute error is within one bin of 245 µm. Acceptance requires both. Conditional RMSE includes only correctly assigned exposures and must be read alongside the failure count.

**Results:** 0–300 counts SD: 200/200 accepted at each tested level. At 600 counts: 100 assignment failures, 103 gap failures and 97 accepted. At 1000 counts: 191 assignment failures, 189 gap failures and 9 accepted. Conditional gap RMSE is 0.439 µm without noise and 1.529 µm at 600 counts. These finite Monte Carlo counts are not exact failure probabilities or instrument accuracy specifications.

**Design decision:** Retain independent assignment validation; a gap-only tolerance can pass the wrong interfaces. The experiment brackets detector failure for this signal level, not a universal camera-noise limit. No shot noise, clipping, quantization, saturation, pixel integration, uncertain background or wavelength calibration is modeled; high-noise negative counts represent idealized signed readout. No upstream code added; existing pinned OCTproZ/prysm attribution applies.

**Exercises**

1. Add 450 counts SD and measure acceptance and conditional RMSE.
2. Repeat with another seed: how stable are the failure fractions?
3. Explain why conditional RMSE can look good when most assignments fail.
4. Propose a calibration-target check that could reject a plausible but incorrect gap.

Weekly synthesis remains due December 16, 2026; this is a daily validation, not a new application.

## Daily validation · Shared calibration uncertainty

**Practical question / PhD student:** If 200 exposures agree, is the spacer gap accurate?

**Predict:** Does averaging remove a 2% error in the calibrated wavenumber step?

![Shared scale error versus gap bias, with true gap and fixed acceptance band](scale_uncertainty.png)

**Professor:** Every exposure uses the same ruler. Averaging brightness noise cannot correct its markings. Here a 2% scale error produces about −5.23 µm gap bias, outside the fixed nominal ±3.60 µm criterion, even though the peak-bin repeatability is essentially zero. Zero scatter reflects a coarse estimator, not perfect precision.

Run `.venv/bin/python scale_uncertainty.py` after setup, or `sh run_demo.sh` for the complete tested case. Allow 30 minutes; prerequisites are lab 1 and the camera-noise extension. Objective: distinguish repeatability from a shared systematic error. Change only `scale_percent` in `evaluate` and measure gap bias in µm.

| Optics | Sensor acquisition | Processing | Validation |
|---|---|---|---|
| Same 180/425 µm surfaces in air | 1024 pixels; independent 30-count Gaussian read noise per exposure | One assumed k-step shared across 200 FFTs | Signed gap bias against 245 µm; sample SD across exposures |

Let ε be the fractional assumed k-step error and g the true gap. Since z = πm/(NΔk), the continuous prediction is ĝ = g/(1+ε), with bias −gε/(1+ε). For small independent calibration uncertainty uε, first-order propagation gives ug ≈ g uε. This sweep is a bounded sensitivity study, not a probability distribution or confidence interval. The measured curve also includes the original finite-bin error: at zero scale error the recovered gap is 244.561 µm. Code comments identify the shared calibration and independent noise; `test_scale_uncertainty.py` checks the exact scaling law and a repeatable but unacceptable measurement.

**Design decision:** Check the scale with an independently characterized spacer. Do not infer calibration accuracy from repeated exposures. Acceptance uses the fixed nominal depth bin, not a tolerance that expands with the erroneous scale.

**Exercises**

1. Predict the sign of gap bias for a −1% scale error and verify it.
2. Estimate the calibration uncertainty needed for 1 µm gap uncertainty using ug ≈ g uε.
3. Increase exposure count from 200 to 400. Explain why shared bias survives.
4. Explain why bin locking can produce zero sample SD despite nonzero uncertainty.

**Limits and provenance:** Same synthetic sample, exact background, ideal uniform-k sampling and original code as lab 1; existing pinned OCTproZ/prysm attribution applies. No new external implementation. No shot noise, wavelength-dependent calibration residuals, drift model, or peak interpolation. The truth-assisted tolerance is an educational validation criterion, not instrument certification. This is a daily validation within the Dec 10–16 case; the weekly synthesis is due Dec 16.


## Daily validation · An independent spacer (Dec 14)

**Practical question / prediction:** Can one known spacer repair a shared spectral-scale error on an unseen assembly? Predict whether a perfect calibration fit guarantees perfect held-out gaps.

![Held-out gap errors with ground truth and acceptance band](spacer_validation.png)

**PhD student:** Why measure another spacer when the repeated readings agree?

**Professor:** Repeating a measurement checks consistency. A known spacer checks the ruler. But our FFT rounds each surface to a depth bin, so correcting the ruler cannot remove every rounding error.

Allow 30–45 minutes after labs 1–2 and the scale-error validation. Objective: fit a scale on an independent target and assess transfer without fitting the test answers. Run `.venv/bin/python spacer_validation.py` after `sh run_demo.sh` sets up dependencies. One design knob: the stated reference-spacer error in `evaluate(reference_error_um=...)`.

| Optical design | Acquisition | Processing | Validation |
|---|---|---|---|
| Separate 200 µm air spacer; same front surface at 180 µm | Same 1024 uniform-k pixels and source; noiseless acquisition | Multiply measured gaps by a single reference-derived factor | Hold out 125, 245, 325 and 400 µm gaps; compare to fixed ±3.60 µm tolerance |

Let G be the true reference gap, g its FFT estimate and h an unknown gap estimate, all in µm. Fit c = G/g and report c h. For a continuous estimator with assumed k-step error ε, g = G/(1+ε); thus c cancels the shared scale error. With discrete peak bins, residual quantization remains. A reference certificate error δ instead multiplies all corrected values by 1+δ/G. The annotated code fits c before evaluating any held-out target; test truth is used only to score recovery.

The JSON records each raw and corrected result at +2% assumed k-step error. The 245 µm assembly initially fails the one-bin tolerance; all four corrected held-out gaps pass. These are deterministic synthetic checks, not confidence intervals or instrument accuracy. Reference uncertainty, drift between spacer and assembly, wavelength nonlinearity, refractive index, dispersion, peak misassignment and real camera noise require separate validation. The calibration spacer is an additional synthetic acquisition; the original layered sample remains the 180/425 µm assembly. Existing pinned OCTproZ/prysm attribution applies; no external code was copied for this extension.

1. Set the reference certificate error to +2 µm. Predict the fractional transfer error before running.
2. Change the held-out gaps by 1 µm increments. Explain the staircase residual in physical units.
3. Replace the 200 µm reference with a longer spacer consistently in the code. Does quantization matter less?
4. Explain why a scale correction cannot repair incorrect surface assignment.

Weekly figure-led case synthesis remains scheduled for Dec 16; this is a daily validation milestone.

## Daily validation · Acceptance margin (Dec 15)

**Practical question / prediction:** Does a nominally passing calibrated air gap still pass when the reference spacer has a bounded certificate error? Predict which held-out gap fails first.

![Acceptance margin versus reference error bound, with true gaps labeled](acceptance_margin.png)

**PhD student:** All four spacers passed yesterday. Can we accept the measurement process?

**Professor:** A result just inside the limit has little room for an imperfect ruler. The 400 µm target has only 0.0251 µm nominal margin. A reference error bound larger than 0.01264 µm exhausts it in this model. Passing a few ideal simulations is therefore insufficient to qualify an instrument.

Allow 30–45 minutes; prerequisites: FFT depth recovery and independent-spacer validation. Objective: turn a nominal residual into a bounded acceptance budget. Run `sh run_demo.sh`, or `.venv/bin/python acceptance_margin.py` after setup. Change one knob: `budget(bound_um=0.5)`, the symmetric bound on the 200 µm reference certificate error.

| Optical design | Sensor acquisition | Processing | Mathematical validation |
|---|---|---|---|
| Same layered assembly and independent air spacer | Same noiseless 1024-pixel uniform-k camera | Reference-derived scale and discrete FFT peak bins | Exact endpoint bound on held-out gap error; fixed ±3.596484375 µm tolerance |

Let H be the nominal corrected gap, h the true held-out gap, G=200 µm the reference, and δ its certificate error. The signed error is e(δ)=H−h+(H/G)δ. For |δ|≤b and H>0, the maximum absolute error is |H−h|+(H/G)b. The margin is M=T−max|e|, with fixed tolerance T. Accept under this bounded model only if M≥0. This is an exact affine worst-case calculation, not a standard uncertainty, confidence interval or distribution. Code comments identify the sensitivity coefficient; tests compare the analytic bound with both certificate-error endpoints and check the threshold.

At b=0.5 µm, worst errors for true 125/245/325/400 µm gaps are 0.3125/2.7500/4.3750/4.5625 µm. The original 245 µm assembly retains 0.8465 µm margin; the two larger held-out gaps fail. To keep all four passing in this restricted model requires b≤0.01264 µm. This is a diagnostic budget requirement, not a recommended achievable reference specification. Improve the estimator's bin quantization and revalidate across depths before choosing hardware solely from this number.

1. Set b=0 and recover yesterday's nominal acceptance decision.
2. Predict the 400 µm target's margin at b=0.1 µm, then verify.
3. Derive each target's maximum b and explain why the largest gap limits this set.
4. Explain why adding camera noise or scale drift requires a new budget rather than reusing this guarantee.

Limits: only bounded reference error is added; quantization residuals are fixed at these four synthetic depths. No drift, shot/read noise, dispersion, refractive-index uncertainty or peak misassignment is budgeted here. This does not establish instrument accuracy. Existing pinned OCTproZ/prysm license and commit attribution applies; this extension is original code with no new external implementation. Weekly synthesis remains due Dec 16.
