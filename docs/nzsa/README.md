# Flexible Spectral Models for Gravitational-Wave Astronomy

Avi Vajpeyi, NZSA 2026. Open a clip below or open `docs/nzsa/index.html` in a browser from your checkout to use the [gallery](index.html). Each MP4 is the full slide from the stationary multivariate LogPSplinePSD review, with the reviewed timing at 720p and 24 fps.

| Slide | Clip | Duration |
|---|---|---:|
| 03 | [Gravitational waves reach Earth](media/03-BinaryToEarth.mp4) | 12 s |
| 05 | [Earth and the LISA constellation](media/05-EarthAndLISA.mp4) | 14 s |
| 06 | [LISA’s three channels](media/06-Channels.mp4) | 6 s |
| 07 | [From channels to a spectral matrix](media/07-SpectralMatrix.mp4) | 8 s |
| 09 | [Coarse-graining the periodogram](media/09-CoarseGraining.mp4) | 11 s |
| 12 | [How the curvature penalty smooths a fit](media/12-SplinePenalty.mp4) | 10 s |
| 13 | [The Bayesian model](media/13-BayesianModel.mp4) | 8 s |
| 14 | [VI warm-starts NUTS](media/14-SharedPosterior.mp4) | 12 s |

The [editable Manim scenes and rendering instructions](../../scripts/nzsa_stationary/) include the source-only Cholesky and Beijing scenes and identify their required inputs.

Slide 09 pools six neighbouring estimates in each frequency band. Slide 13 shows the conditional spline-weight prior. Slide 14 starts the Hamiltonian sampler from the variational guide. [Manuscript](https://arxiv.org/html/2607.04833v2) · [Paper analysis scripts](https://github.com/nz-gravity/lisa_multivar_logpsplines_study)
