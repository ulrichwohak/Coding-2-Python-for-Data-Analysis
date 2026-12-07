# Session 6 · Reconstructing a Multinomial Logit Analysis

Use this worksheet after completing [Lecture 17](../lectures/lecture17-multinomial-logit/).

## Initial prompt

> Use SHARE data to model smoking status as a function of education.

## Develop your specification

- Define the three categories and say how the two smoking flags determine membership.
- State the reference outcome and explain which probability ratio each coefficient describes.
- Specify the education values to use for comparing fitted probabilities.
- Distinguish the difference from 12 to 13 years of education from the average marginal
  effect and the marginal effect at mean education.

## Improved prompt scaffold

> Use `data/raw/share_health_course.csv` to answer `[QUESTION]`. Create the outcome using
> `[CODING RULES]` and report the count in each category. Fit a multinomial logit using
> years of education and `[REFERENCE CATEGORY]`. Explain one education coefficient and its
> exponentiated value. Plot the fitted probabilities and check `[PROBABILITY CONSTRAINT]`.
> Report the change from 12 to 13 years of education and both marginal effect summaries in
> `[UNITS]`.

## Audit the reconstruction

- Do the category counts and probability column labels match the live-coded notebook?
- Does the interpretation preserve the reference outcome and the probability ratio?
- Do the three fitted probabilities add to one for each profile?
- Do the marginal effects add to zero across the three outcomes before rounding?
- Does the output describe the estimates as associations from the teaching sample?
