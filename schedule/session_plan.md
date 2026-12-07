# Coding 2 Session Plan

Coding 2 meets on Mondays from **15:40 to 17:20**, from **2 November to 7 December 2026**.
There are six scheduled 100-minute meetings. The room remains to be confirmed.

Sessions are class meetings. Lecture folders 12–20 contain nine topic units: one meeting can
cover several topics, and a topic may continue into a later meeting. Sessions 1–4 show the
original plan. Session 5 records the topic covered, and Session 6 shows the plan for 7 December.

## Schedule

| Session | Date | Live coding and discussion | Reconstruction worksheet | Homework |
| --- | --- | --- | --- | --- |
| 1 | 2 Nov 2026 | [Course introduction](../lectures/lecture00-intro/) and [simple linear regression](../lectures/lecture12-simple-linear-regression/) using Vienna hotel prices | [Regression](../prompts/session01-regression-reconstruction.md) | One homework: [simple linear regression](https://github.com/ulrichwohak/coding2-debug-12-simple-linear-regression) |
| 2 | 9 Nov 2026 | Continue [multiple-regression workflow](../lectures/lecture13-multiple-regression-workflow/), then [categorical variables and interactions](../lectures/lecture14-categorical-variables-interactions/) and [diagnostics and transformations](../lectures/lecture15-diagnostics-transformations/) using hotel prices | [Specification and diagnostics](../prompts/session02-specification-diagnostics-reconstruction.md) | One homework; repository announced with its release |
| 3 | 16 Nov 2026 | [Logistic regression](../lectures/lecture16-logistic-regression/) using SHARE health data | [Binary outcomes](../prompts/session03-binary-outcomes-reconstruction.md) | One homework on the session material |
| 4 | 23 Nov 2026 | [Validation and resampling](../lectures/lecture18-regularization-pipelines/validation_resampling.ipynb) and [regularization and pipelines](../lectures/lecture18-regularization-pipelines/) using Airbnb listings in Hackney | [Validation and regularization](../prompts/session04-validation-regularization-reconstruction.md) | One homework on the session material |
| 5 | 30 Nov 2026 | [Binary logistic regression](../lectures/lecture16-logistic-regression/) using SHARE health data | [Binary outcomes](../prompts/session03-binary-outcomes-reconstruction.md) | One homework on the session material |
| 6 | 7 Dec 2026 | [Multinomial logit](../lectures/lecture17-multinomial-logit/) using SHARE health data, course synthesis, and exam preparation | [Multinomial logit](../prompts/session06-multinomial-logit-reconstruction.md) | One homework on the session material |

## Additional topic materials

- [Unsupervised learning](../lectures/lecture19-unsupervised-learning/) using World Management Survey data, with its [reconstruction worksheet](../prompts/session05-unsupervised-reconstruction.md).
- [Regression trees](../lectures/lecture20-regression-tree/) using used-car prices, with its [reconstruction worksheet](../prompts/session06-tree-reconstruction.md).

## Assessment

- **Six debugging homeworks, one per session: 40% in total**, equally weighted.
- **Written closed-book final exam, without a computer: 60%.** The registrar will announce the slot.
- **Passing threshold: 50/100 overall.**

Assignment releases specify the repository, deadline, and submission channel. The nine
topic lectures do not create nine separate graded homeworks. Existing debugging repositories
remain separate projects; the homework release determines which project students submit.

## Teaching method

Students first type and discuss the analysis with the instructor. Once that work is
complete, each student develops their own prompt asking an LLM to reconstruct the analysis.
They compare responses against the executed human-built notebook for sample choices,
units, workflow, terminology, numerical results, and interpretation. Worksheets provide
a starting point for individual prompts rather than one shared answer.

Individual LLM use also belongs in the debugging homeworks, where students must reproduce
the problem, test proposed fixes, and explain the corrected analysis. Optional notebook
extensions provide depth when time allows.

## Opening slides

- [PDF for presenting or printing](../lectures/lecture00-intro/presentation/course-introduction.pdf)
- [Editable PowerPoint with speaker notes](../lectures/lecture00-intro/presentation/course-introduction.pptx)
- [LLMs, CEU AI and FirstRung slides](../lectures/lecture00-intro/presentation/llms-ceu-ai-firstrung.pdf)
- [Short word-vector arithmetic demonstration](../lectures/lecture00-intro/word_vector_arithmetic.ipynb)
