# Conference-talk visual assets

Twelve slide-scale assets for the 15-minute multivariate LISA spectral-matrix talk.
The PNGs are 300 dpi for static figures and high-resolution fallbacks for the
animations. The original MP4 assets are silent H.264 at 25 fps; `C1` is 30
fps. GIFs loop forever.

[Play the NZSA 2026 animations](https://avivajpeyi.github.io/lisa_talk_plots/) · [Gallery files](docs/nzsa/) · [Editable Manim source](scripts/nzsa_stationary/)

## Assets

| ID | Slide | Files | What it shows |
|---|---:|---|---|
| B1 | 2 | `B1_whitening.{pdf,png}` | Two-panel, instrument-only whitening comparison with an injected 0.8--8 mHz chirp. The controlled noisy epoch has four-times-nominal test-mass ASD; the correct model uses that realised covariance, while the wrong-epoch model uses nominal `noise5a`. A shared colour scale shows the residual low-frequency structure left by the stale PSD. No Galactic foreground or raw-data panel is included. |
| B2 | 3 | `B2_links_to_matrix.{pdf,png}` | Six directed links feed three shared-arm TDI channels and therefore a 3x3 spectral matrix. `B2_stage1`, `B2_stage2`, and `B2_stage3` are progressive click-through reveal files. |
| A1 | 5 and 12 | `A1_orbit.{mp4,gif,png}` | One ESA-orbit year in a co-rotating view. The triangle display exaggerates arm flex by x8, stated on-figure; the inset uses the real arm lengths. The right panel evaluates the existing X2 analytic transfer factor using the current mean arm length, so the 0.03/0.06/0.09 Hz nulls move in physical frequency. |
| A2 | 5 | `A2_asymmetry.{mp4,gif,png}` | The six test-mass and six OMS ASDs are linearly interpolated from symmetric `noise4a` levels to realistic `noise5a` levels. At every frame the PyTDI X2/Y2/Z2 response is re-evaluated and XYZ/AET coherence is recomputed; plotted coherence curves are not endpoint interpolations. The AET panel is explicitly zoomed to 0--0.075. |
| A3 | 5 or transition to results | `A3_orbit_coherence.{mp4,gif,png}` | A single mission clock drives an exaggerated co-rotating orbit view, XYZ squared coherence, and AET squared coherence. Each frame combines the six ESA directed arm delays with the six realistic `noise5a` MOSA spectra, recomputes the full XYZ covariance, and only then rotates it to AET. |
| A4 | conceptual symmetry test | `A4_symmetry_breaking.{mp4,gif,png}` | Controlled toy with separate arm-length and MOSA-noise inequality controls. The loop visits unequal arms alone, both asymmetries together, and unequal MOSAs alone before returning to the ideal instrument. Coherences are recomputed from the underlying delays and ASDs at every frame. |
| B4 | background/setup | `B4_aet_validity.{pdf,png}` | Explains why the fixed AET rotation is valid in the ideal symmetric instrument: equal arms and identical MOSA noise make XYZ interchangeable, so A/E/T align with the noise eigenmodes. The lower strip states the exact boundary: after symmetry breaking, diagonality is no longer guaranteed. |
| B3 | 13 | `B3_time_frequency_gap.{pdf,png}` | Qualitative analytic simulation of `S(t,f)` using the Robson--Cornish--Liu spectral shapes and Digman--Cornish annual A-channel harmonics, with a seven-day missing-data interval. It is not an inference result and contains no superseded metrics. |
| C1 | P-spline basis explainer | `C1_pspline_explainer.{mp4,gif,png}` | Minimal white-slide Manim animation in the visual style of the supplied basis figure. It opens directly on the fitting view: seven colour-matched weights move left-to-right until the black weighted sum recovers the constructed grey target, then return right-to-left to the exact initial state for seamless looping. The standard cardinal cubic bases retain their natural peak of 2/3. |
| D1 | results | `D1_noise4a_relative_error.{pdf,png}` | RISE versus the 1-, 6-, and 12-month observation durations for H0, H1, and H2 on the symmetric `noise4a` dataset. |
| D2 | results | `D2_noise5a_relative_error.{pdf,png}` | RISE versus the same observation durations for H0, H1, and H2 on the asymmetric `noise5a` dataset, with the 30x H0-to-H2 error reduction at 1 month highlighted. D1 and D2 use the same logarithmic percentage scale for direct comparison. |
| E1 | transition into LISA/GBs | `E1_rjmcmc_birth_death.{mp4,gif,png}` | Conceptual RJMCMC birth/death loop for two overlapping narrow-band tracks. Adding a second source removes structured residual power and changes the model dimension from one source to two; the matching death move closes the reversible loop. The on-figure footer states that the illustration is not a LISA response simulation or recovery result, and the acceptance caption retains fit, prior, proposal, and Jacobian terms. |

Exact machine-readable settings are in `parameters.json`.

## Regeneration

Use the environment for `wdm_psd/wdm_psd`, which already contains NumPy,
SciPy, Matplotlib, Pillow, HDF5, `lisaorbits`, `lisaconstants`, and PyTDI. FFmpeg
and Poppler (`pdftotext`) must be on `PATH`.

```bash
cd /Users/avi/Documents/presentations/multivar_pspline
MPLCONFIGDIR=.codex_fig_build/mpl \
  /Users/avi/Documents/projects/wdm_psd/wdm_psd/.venv/bin/python \
  talk_figures/build_all.py
```

For quicker iteration, run any generator separately:

```bash
PYTHONPATH=talk_figures/scripts \
  /Users/avi/Documents/projects/wdm_psd/wdm_psd/.venv/bin/python \
  talk_figures/scripts/make_static_assets.py
```

Replace the final script with `make_a1_orbit.py` or
`make_a2_asymmetry.py` for one animation, or `make_e1_rjmcmc_birth_death.py`
for the trans-dimensional bridge. Run `qa_assets.py` after manual
changes.

### P-spline explainer (Manim)

`C1` uses [Manim Community Edition](https://www.manim.community/) rather than
the separate ManimGL package. Render it in an isolated environment so the talk
asset dependencies do not alter the scientific environment:

```bash
cd /Users/avi/Documents/presentations/multivar_pspline
MPLCONFIGDIR=.codex_fig_build/mpl \
  python3 talk_figures/scripts/make_c1_equation.py
uvx --from manim manim \
  -qh --format=mp4 --media_dir talk_figures/_manim_media \
  talk_figures/scripts/make_c1_pspline_explainer.py PSplineExplainer
```

The rendered file is written below
`talk_figures/_manim_media/videos/make_c1_pspline_explainer/1080p30/` (the
exact quality-directory suffix can vary by Manim release). Copy the approved
render to `talk_figures/C1_pspline_explainer.mp4` before inserting it in the
deck. The checked-in MP4 is 1920x1080 at 30 fps and lasts 8.46 seconds; the
GIF is a 1000-pixel-wide looping fallback, and the PNG is the fitted-state
fallback. `make_c1_equation.py` renders the exact expansion as a transparent
vector SVG using Matplotlib mathtext, so the scene does not require a full
LaTeX installation.

## Scientific provenance and boundaries

- A1 reads the ESA orbit/light-travel-time archive at
  `/Users/avi/Documents/projects/wdm_psd/lisa_data_generation/noise2a/orbits.h5`.
- A2 uses the public PyTDI second-generation Michelson combinations and the six
  per-MOSA `noise5a` ASDs already recorded in
  `/Users/avi/Documents/projects/lisa_logpspline/src/segwo.py`. The local
  frequency-domain projection reproduces the saved SEGWO `noise5a` covariance
  with relative Frobenius difference `3.5e-15` on the validation grid.
- B1 is a controlled instrument-only wrong-epoch example built from the same
  analytic per-MOSA X2 covariance used elsewhere. The noisy epoch scales all
  six `noise5a` test-mass ASDs by four while leaving OMS levels unchanged; the
  stale model uses the nominal `noise5a` levels. No Galactic component enters
  either the data or either whitening model.
- B3 imports the analytic Robson, Cornish & Liu (2019) PSD fits and the Digman &
  Cornish (2022) annual harmonic coefficients from
  `tv_pspline_psd/datasets/lisa_tdi.py`.
- B3 deliberately does not use the corrected coarse-likelihood inference run,
  and it makes no recovery, uncertainty, coverage, or performance claim.

## Design notes

The palette follows the current deck's orange accent, with blue and purple
series distinguished by line style as well as colour. Labels are sized for an
approximately eight-inch-wide projected figure. No asset has a baked-in slide
title; only axes, legends, panel identifiers, and required honesty annotations
are included.

`C1` has no title, basis-only introduction, or penalty sequence: it opens on the
complete fitting view on the deck's white background. A left-to-right sweep
settles onto the recorded target weights; after a short hold, a right-to-left
sweep restores the exact initial state so repeated playback is continuous. The
dashed target is constructed from the same seven basis functions, so exact
recovery is true by construction; it does not depict an inferred posterior or
a fit to data.
# lisa_talk_plots
