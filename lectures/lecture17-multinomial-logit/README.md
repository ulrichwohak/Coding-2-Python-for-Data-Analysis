# Lecture 17: Multinomial Logit

This live-coding lecture builds on Lecture 16 using the same SHARE sample. Students
construct a three-category smoking outcome, fit a multinomial logit with years of
education, and plot the fitted probability of each category. They interpret coefficients
relative to a common reference outcome, then report a one-year probability difference,
average marginal effects and marginal effects at mean education in percentage points.

## Materials

- [Multinomial logit notebook](multinomial_logit.ipynb)
- Dataset `data/raw/share_health_course.csv`
- [Session 6 reconstruction worksheet](../../prompts/session06-multinomial-logit-reconstruction.md)
- [SHARE case and variable definitions](https://gabors-data-analysis.com/datasets/share-health/)

## Live coding

1. Tabulate current smoking and smoking history. Define the outcome and inspect the counts.
2. Derive the three probabilities from two scores and one reference outcome.
3. Fit the model and interpret one education coefficient as a probability ratio multiplier.
4. Plot the three fitted probabilities and check that they sum to one.
5. Compare a one-year probability change with the average slope and the slope at mean education.

Use the worksheet after students have completed the analysis. It checks outcome coding,
category order, probability sums and interpretation in percentage points.
