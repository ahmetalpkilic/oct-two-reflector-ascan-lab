# Can spectral OCT accept an assembled air gap?
**Weekly engineering case · December 10–16, 2026**

An assembly engineer needs to inspect the air gap between facing surfaces without dismantling a lens stack. The application is grounded in [published low-coherence lens-stack measurements](https://www.nature.com/articles/s41598-019-53369-x); this case uses synthetic data, not those instrument measurements. Our reference task is a 245 µm air gap between surfaces at 180 and 425 µm. Acceptance means recovering the gap within a fixed ±3.5965 µm tolerance, with both interfaces correctly assigned.

**Predict:** If repeated readings agree perfectly, can the assembly still fail?

![Reference-error budget: labeled true gaps and remaining acceptance margin](acceptance_margin.png)

**PhD student:** All four calibrated gaps passed with an exact reference. Why do two fail when the reference error is bounded by ±0.5 µm?

**Professor:** Calibration replaces one ruler with another. The second ruler also has error, and the FFT rounds surface positions to a grid. A result near the tolerance edge has little room left for either effect. Repeated agreement cannot prove the ruler is correct.

## Results and engineering decision

| Experiment | Verified result | Design implication |
|---|---|---|
| Uniform-wavenumber FFT | 244.561 µm recovered versus 245 µm truth | Recover both interfaces; do not mistake their weaker mutual-interference peak for a surface |
| Wavelength camera | Correct calibration recovers 244.56 µm; 5% span error gives 232.92 µm | Calibrate wavelengths independently and resample uniformly in wavenumber |
| Source bandwidth | For the controlled 10 µm pair, 37 nm is the first tested bandwidth with ≥20% valley dip | Bandwidth controls axial coherence resolution; phase and amplitude affect the two-interface criterion |
| Lateral pupil correction | Lateral amplitude width 17.81 → 5.63 µm; recovered site separation 17 → 12 µm (truth 12 µm) | Correcting known pupil phase improves lateral localization; axial width remains 9.42 µm |
| Read-noise stress | At 600 counts SD, 97/200 exposures accepted | Report assignment failures alongside conditional recovery error |
| Shared scale error | +2% assumed k-step gives −5.234 µm gap bias | Averaging cannot repair systematic calibration error |
| Independent 200 µm spacer | Original assembly bias improves to −2.143 µm | Validate correction on gaps excluded from calibration |
| Bounded reference error | ±0.5 µm bound leaves 0.8465 µm margin at 245 µm; 325/400 µm targets fail | Nominal passes do not qualify the measurement process |

The best-supported approach is independent spectral calibration, uniform-k reconstruction, explicit interface checks and spacer calibration followed by held-out validation. The original assembly passes the restricted reference-error budget, but the tested process does **not** pass across all four held-out gaps. Improve peak localization beyond discrete bins and revalidate before specifying hardware. The calculated all-four reference bound of 0.01264 µm is a diagnostic of this estimator's tiny margin, not an instrument recommendation.

![B-scans and lateral profiles with marked ground truth](lateral.png)

**PhD student:** Can adaptive optics replace a broader source?

**Professor:** No. Source bandwidth distinguishes depths; focusing distinguishes sideways positions. Here correction exactly cancels a known pupil phase, without estimation error, actuator limits or feedback delay. That is an ideal optical bound.

## Reproduce and explain

Run `sh run_demo.sh` from the repository. It installs dependencies, runs 23 tests and regenerates all nine experiment figures. Each core lab is independently runnable after setup; the README provides derivations, conventions, parameters and exercises. Original code and synthetic data are MIT licensed; README attribution records reviewed OCTproZ and prysm revisions and license distinctions. No upstream code is copied.

For a 30–45 minute synthesis session, change only the reference bound in `acceptance_margin.budget(bound_um=...)`. Predict which target fails first, measure its margin in µm, and explain whether you would accept the process. The bound uses M = T − (|H−h| + H b/G), where T is tolerance, H the corrected gap, h ground truth, b the reference-error bound and G = 200 µm the reference gap. This is an exact affine worst-case bound for this restricted model, not a confidence interval.

**Limitations:** Noise, calibration-scale and reference-error studies are separate controlled experiments, not a combined instrument uncertainty budget. No real instrument validation, dispersion, drift, refractive-index uncertainty, nonlinear wavelength-map residuals or realistic AO feedback is included. Truth-assisted interface checks are educational scoring, not a deployable blind detector. Simulated recovery does not establish instrument accuracy.

**Weekly endpoint:** Four core labs and the calibration/acceptance investigations are complete. Next weekly application: phase-shifting step-height metrology, using prior interferometry projects as prerequisites. Its bounded series will recover a step, introduce phase-step miscalibration, then evaluate a correction on held-out step heights. AR/VR eyebox and optical-classifier robustness follow in separate cases.
