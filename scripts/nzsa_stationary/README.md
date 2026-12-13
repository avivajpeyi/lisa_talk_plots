# Rebuild the stationary NZSA animations

From the repository root, use an isolated Python 3.12 environment with FFmpeg, FFprobe, Liberation Sans and the Cairo/Pango system libraries. The scene-specific requirements pin the versions used for the review. Existing talk generators use their own environment.

```sh
python3.12 -m venv .venv-nzsa
. .venv-nzsa/bin/activate
python -m pip install -r scripts/nzsa_stationary/requirements.txt
python scripts/nzsa_stationary/render.py _manim_nzsa
```

The command renders the eight gallery scenes and writes their normalized H.264 clips under `_manim_nzsa/clips/`. For a single scene, append its class name, for example `SplinePenalty`. The original review used FFmpeg 7.1.6. Font files, encoders and platform versions can affect pixel or container hashes. The [gallery media](../../docs/nzsa/media/) are the actual reviewed exports.

The reviewed exports for 09, 13 and 14 use the frame functions in `lectern/` and the FFmpeg encoder in the renderer. The Manim scene classes use the same editable frames. The two opener clips are the embedded 720p movies from slides 03 and 05. Their editable scenes use only Manim geometry and fonts. The source renderer recreates the sequence and chapter timing. The remaining three gallery clips use the original Manim renderer. Slide 09 averages six fine-frequency values per coarse bin. Slide 13 uses a duration-normalised bin mean, weights both likelihood terms by the contributing count, and gives the conditional Gaussian prior for each coefficient vector. Slide 14 initializes NUTS with a draw from the fitted VI guide.

```sh
(cd scripts/nzsa_stationary && python -m lectern.check_math)
python scripts/nzsa_stationary/render.py _manim_nzsa CoarseGraining BayesianModel SharedPosterior
```

## Optional LISA results artwork

The source for the earlier results sequence is in `lectern/results.py`. To reproduce it, first download the [original vector Figure 3b](https://arxiv.org/html/2607.04833v2/triangle_noise5a_eta0p5.svg). The extractor checks its SHA-256 and uses Inkscape to isolate the published curves and credible bands. The diagonal panels show XYZ power spectra and the lower triangle shows coherence magnitudes. Phase is omitted. The comparison uses the published one-month XYZ matrix errors from Table 2. [Manuscript and tables](https://arxiv.org/html/2607.04833v2) · [Exact paper analysis scripts](https://github.com/nz-gravity/lisa_multivar_logpsplines_study)

```sh
cd scripts/nzsa_stationary
python -m lectern.extract_figure /path/to/triangle_noise5a_eta0p5.svg
for n in 15 17 18 19; do python -m lectern.render "$n" /tmp/nzsa-optional; done
```

The original `LISAResults` CLI name still renders the earlier two-panel view from the existing Fig. 3b raster. It is available by explicit request. Figure artwork by Avi Vajpeyi, Renate Meyer, Patricio Maturana-Russel and Jianan Liu. [Figure licence](https://creativecommons.org/licenses/by/4.0/)

## Two scenes with separate original artwork

The reviewed `Cholesky` and `BeijingBasis` scene definitions are included as source only. They depend on the exact L2D slide plate and Beijing GIF used for the talk. To regenerate either scene locally, place your authorized copy in `scripts/nzsa_stationary/assets/` using the corresponding filename and pass the scene name to `render.py`. The repository's earlier C1 basis animation is a separate render.

| Scene | Input | SHA-256 |
|---|---|---|
| Cholesky | `cholesky.png` | `5e7f3b7942fcee65d767b3463ca6e2f509fd9f3abaf683aa4e03ffe94edd7928` |
| BeijingBasis | `beijing-basis.gif` | `2e5062a755eb25e286e9eabe040f5241e45e87d338bc33b6ce49dd342831eb42` |
