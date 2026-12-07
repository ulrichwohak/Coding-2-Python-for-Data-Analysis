# Lecture 18: Regularization and Pipelines

This 38-minute live-coding lecture uses the Airbnb case. Students place imputation,
scaling, and encoding inside a pipeline; tune Ridge and LASSO with cross-validation; inspect
shrinkage; and evaluate the selected workflow once on the untouched holdout.

## Materials

- [Regularization and pipelines notebook](regularization_pipelines.ipynb)
- [Validation and resampling companion notebook](validation_resampling.ipynb) introduces the
  holdout split, five-fold cross-validation, and RMSE using the same Airbnb data. It adapts
  the cross-validation workflow from Gábor's used-car case.
- Dataset: `data/raw/airbnb_hackney_course.csv`
- Reconstruction worksheet: `prompts/session04-validation-regularization-reconstruction.md`
- Source backbone: Gábor's Chapter 14 Airbnb LASSO case

## Reconstruction exercise

The generated workflow is treated as adversarial code review. Students audit split order,
preprocessing scope, metric signs, tuning data, random seeds, unknown categories, and the
one-time use of the holdout set.
