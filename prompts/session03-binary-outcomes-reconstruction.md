# Session 3: Reconstructing a Binary-Outcome Analysis

Use this worksheet after completing Lecture 16.

## Initial prompt

> Predict whether people remain healthy and evaluate the classifier.

## Develop your specification

Clarify:

- the outcome and its positive class;
- observed proportions and an example of an LPM prediction outside 0–1;
- the first logit fit on the full sample, followed by the train/test split and refit;
- coefficients, odds ratios, marginal effects, and predicted probabilities;
- probability metrics before classification metrics;
- calibration, Brier score, log loss, and ROC AUC;
- threshold choice and the costs of false positives and false negatives.

## Improved prompt scaffold

> Using `data/raw/share_health_course.csv`, analyze `[QUESTION]`. The positive outcome is
> `[POSITIVE CLASS]`. Fit the LPM and logit on the full sample to show how they differ.
> Explain the differences among `[QUANTITIES]`. Then use a stratified split with
> `random_state=42` and refit the same logit formula on the training rows. Evaluate its
> test-set probabilities using `[METRICS]`; then classify using `[THRESHOLD RULE]` and
> report `[CLASSIFICATION OUTPUTS]`. Do not use the full-sample fit for test-set scoring
> or use test-set results to change the formula.

## Audit the reconstruction

- Does it use the training-only fit for test-set predictions and metrics?
- Does it distinguish log odds, odds ratios, marginal effects, and probabilities?
- Does it calculate ROC AUC from probabilities rather than class labels?
- Does it treat 0.50 as a decision rather than a universal truth?
- Does its interpretation preserve the positive-class definition?
- Which metric names differ from the terms used during live coding?
