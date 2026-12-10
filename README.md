# UIS Labs

![UIS Labs — Observe, infer, verify](hero.svg)

**Six reproducible experiments in evidence, uncertainty, and verification.** Runs locally with Python; no AI API or account needed.

## What is UIS?

Universal Information Science (UIS) is an exploratory research and teaching proposal by **walker512**. Its central question is: **Given a limited budget of observations, time, or computation, what evidence is sufficient to support a claim?** The project compares examples from statistics, measurement, and decision-making to look for shared mathematical structure, and to see where the analogy breaks. It does not propose a new physical law or claim that UIS is an established discipline.

In this release, each lab starts with a question, states the assumptions, and leaves behind an output you can independently inspect or reproduce. The experiments use familiar methods: sampling, binomial probabilities, least squares, and mutual information.

## Read the whitepaper

[**Download the Chinese whitepaper (PDF, 106 pages, 16.3 MiB)**](UIS-Whitepaper-ZH.pdf)

The whitepaper introduces the motivation and background, including measurement, uncertainty, and independent verification, and offers paper-and-pencil and computational exercises. It is a teaching and discussion volume. For independently runnable examples without the book, start with the six labs below.

## The six labs

| # | Question | What to look for |
|---|---|---|
| 01 | Do 100 records always mean 100 pieces of evidence? | Ten independent samples copied ten times have a sample-mean standard deviation of about **0.317** in the simulation; 100 independent samples give about **0.099**. |
| 02 | How many observations bring a simple classification error below 5%? | For independent observations with 80% accuracy in this model, **7** is the first tested odd sample size below the threshold. Change the assumed accuracy and recompute. |
| 03 | Does a simple historical predictor beat doing nothing? | Fit through 1900, then score one-step predictions on **108** later observations. Persistence has MAE **21.90** and AR(2) **15.09** on this split. This is not a multi-year forecast. |
| 04 | Does a calibration still work away from its training points? | Fit noisy, synthetic spring readings. Estimated stiffness is **29.50 N/m**, versus the generating value **30 N/m**. Inspect errors at both interpolation and extrapolation points. |
| 05 | When is verifying one candidate better than voting? | Compare three independent draws with a perfect verifier to three-vote majority. Replace the perfect verifier with an imperfect one as a follow-up exercise. |
| 06 | How much can a noisy sensor tell us? | Compare 80% and 95% accuracy for a symmetric binary sensor under a uniform prior. Observe how mutual information changes without treating it as universal sensor performance. |

## Run and verify

Use Python 3.12. The pinned packages are intended for reproducing this release; installing them may require internet, but the experiments themselves run offline.

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows Command Prompt: .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python uis_labs.py
python -m unittest -v
```

- **Plots:** Six SVG files in `output/`. Install Noto Sans CJK for the Chinese labels; rendering can differ by system and font.
- **Numbers:** `output/results.json` stores the first four labs' numerical results. Labs 5 and 6 produce analytical curves.
- **Data:** The historical sunspot series and the generated spring inputs are available as CSV files.
- **Checks:** The test runs a clean copy from a different working directory, checks all six SVGs, validates the historical split and selected values, and independently recalculates the binomial curve.

## Sources and boundaries

The annual sunspot table (1700–2008) contains 309 public-domain observations distributed by [statsmodels](https://www.statsmodels.org/stable/datasets/generated/sunspots.html). The spring and duplicate-record experiments are synthetic; the verification and information curves are mathematical illustrations. None of these labs measures a real AI model or establishes a finding about unpublished research.

Source code and README: [MIT](LICENSE). The linked whitepaper is shared for reading and is not covered by the code license. Research manuscripts, submission packages, and private research data are not included.
