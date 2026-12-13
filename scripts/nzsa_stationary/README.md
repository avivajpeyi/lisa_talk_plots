# Rebuild the stationary NZSA animations

From the repository root, use an isolated Python 3.12 environment with FFmpeg, FFprobe, Liberation Sans and the Cairo/Pango system libraries. The scene-specific requirements pin the versions used for the review. Existing talk generators use their own environment.

```sh
python3.12 -m venv .venv-nzsa
. .venv-nzsa/bin/activate
python -m pip install -r scripts/nzsa_stationary/requirements.txt
python scripts/nzsa_stationary/render.py _manim_nzsa
```

The command renders the seven gallery scenes and writes their normalized H.264 clips under `_manim_nzsa/clips/`. For a single scene, append its class name, for example `SplinePenalty`. The original review used FFmpeg 7.1.6. Font files, encoders and platform versions can affect pixel or container hashes. The [gallery media](../../docs/nzsa/media/) are the actual reviewed exports.

- `scenes.py` contains Manim geometry, transitions and timing. `artwork.py` contains the equations, synthetic observations, smoothing system and leapfrog trajectory.
- `Channels`, `SpectralMatrix`, `SplinePenalty`, `BayesianModel`, and `SharedPosterior` generate their artwork from code. The sampler scene illustrates one forward trajectory segment on a two-parameter target. One interior state marks a retained draw.
- `CoarseGraining` and `LISAResults` use the included rasterizations of Figs. 1 and 3b from *Multivariate Bayesian P-spline estimation of spectral density matrices, with application to LISA TDI noise* by Avi Vajpeyi, Renate Meyer, Patricio Maturana-Russel and Jianan Liu. The scenes crop and annotate the source panels. [Figure 1](https://arxiv.org/html/2607.04833v2/blocked_likelihood.svg) · [Figure 3b](https://arxiv.org/html/2607.04833v2/triangle_noise5a_eta0p5.svg) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Two scenes with separate original artwork

The reviewed `Cholesky` and `BeijingBasis` scene definitions are included as source only. They depend on the exact L2D slide plate and Beijing GIF used for the talk. To regenerate either scene locally, place your authorized copy in `scripts/nzsa_stationary/assets/` using the corresponding filename and pass the scene name to `render.py`. The repository's earlier C1 basis animation is a separate render.

| Scene | Input | SHA-256 |
|---|---|---|
| Cholesky | `cholesky.png` | `5e7f3b7942fcee65d767b3463ca6e2f509fd9f3abaf683aa4e03ffe94edd7928` |
| BeijingBasis | `beijing-basis.gif` | `2e5062a755eb25e286e9eabe040f5241e45e87d338bc33b6ce49dd342831eb42` |
