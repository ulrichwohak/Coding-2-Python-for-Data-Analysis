"""Build the Coding 2 live-coding notebooks from reviewable cell sources."""

from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]


def md(text: str):
    return nbf.v4.new_markdown_cell(dedent(text).strip())


def code(text: str):
    return nbf.v4.new_code_cell(dedent(text).strip())


def write_notebook(relative_path: str, cells: list) -> None:
    notebook = nbf.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
        },
    )
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(notebook, path)
    print(f"wrote {path.relative_to(ROOT)} ({len(cells)} cells)")


def word_vector_arithmetic() -> list:
    return [
        md(
            """
            # Word-vector arithmetic

            A word vector is a list of numbers learned from text. We use pretrained
            **GloVe** vectors, not the CEU model. Complete the usual repository setup first.
            """
        ),
        code(
            """
            from gensim.models import KeyedVectors
            words = KeyedVectors.load_word2vec_format("../../data/raw/source/glove-wiki-gigaword-50.gz")
            """
        ),
        md("The word `king` is represented by 50 numbers:"),
        code('words["king"]'),
        md("We can add and subtract the vectors, one number at a time:"),
        code('words["king"] - words["man"] + words["woman"]'),
        md(
            """
            Which word best completes **king - man + woman**?

            Gensim's analogy helper adds the `positive` vectors and subtracts the
            `negative` ones. It first normalizes each vector to length one and excludes
            the input words from the answers, so this is a normalized version of the
            arithmetic above.
            """
        ),
        code('words.most_similar(positive=["king", "woman"], negative=["man"], topn=3)'),
        md(
            """
            This is an approximate relationship, not exact equality. The scores are
            cosine similarities, not probabilities.

            Sources: [GloVe](https://nlp.stanford.edu/projects/glove/),
            [Gensim's vector-arithmetic documentation](https://radimrehurek.com/gensim/models/keyedvectors.html).
            """
        ),
    ]


def lecture12() -> list:
    return [
        md(
            """
            # Lecture 12: Simple Linear Regression

            **Case:** How is a Vienna hotel's room price associated with its distance from
            the city centre?

            We build the analysis in small, typeable steps. The aim is not merely to run
            `ols`; it is to connect the business question, graph, regression line,
            coefficient units, fitted values, and residuals.

            Adapted from the hotel-price cases in Chapters 7–8 of *Data Analysis for
            Business, Economics, and Policy*.
            """
        ),
        md(
            """
            ## 1. Load and define the analysis sample

            Each row is one hotel offer. `price` is the room price in US dollars and
            `distance_miles` is distance from the city centre. We begin with three- and
            four-star hotels in Vienna so the comparison is reasonably focused.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            import statsmodels.formula.api as smf

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            hotels = pd.read_csv("../../data/raw/hotels_course.csv")
            vienna = hotels.query("city == 'Vienna' and accommodation == 'Hotel'").copy()
            vienna.shape
            """
        ),
        code(
            """
            vienna[["hotel_id", "price", "distance_miles", "stars", "rating"]].head()
            """
        ),
        md(
            """
            **Before calculating:** Which direction should the association have? What
            factors besides distance could make two hotel prices different? Those omitted
            variables matter when we interpret the slope.
            """
        ),
        code(
            """
            vienna[["price", "distance_miles", "stars", "rating"]].describe().round(2)
            """
        ),
        md("## 2. See the pattern before fitting a model"),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.scatterplot(data=vienna, x="distance_miles", y="price", alpha=0.65, ax=ax)
            ax.set(title="Vienna hotel prices and distance", xlabel="Distance (miles)", ylabel="Price (USD)")
            plt.show()
            """
        ),
        code(
            """
            vienna["distance_group"] = pd.cut(
                vienna["distance_miles"], bins=[0, 1, 2, 4, np.inf], right=False
            )
            group_means = vienna.groupby("distance_group", observed=True)["price"].agg(["mean", "count"])
            group_means.round(1)
            """
        ),
        md(
            """
            The grouped means describe the sample without imposing a straight line. The
            regression line is a compact approximation: it selects the intercept and slope
            that minimize the sum of squared residuals.
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.regplot(data=vienna, x="distance_miles", y="price", scatter_kws={"alpha": 0.55}, ax=ax)
            ax.set(title="Linear approximation", xlabel="Distance (miles)", ylabel="Price (USD)")
            plt.show()
            """
        ),
        md("## 3. Estimate and interpret the regression"),
        code(
            """
            simple_model = smf.ols("price ~ distance_miles", data=vienna).fit(cov_type="HC3")
            simple_model.summary()
            """
        ),
        code(
            """
            coefficient_table = pd.DataFrame(
                {
                    "estimate": simple_model.params,
                    "robust_se": simple_model.bse,
                    "ci_low": simple_model.conf_int()[0],
                    "ci_high": simple_model.conf_int()[1],
                }
            )
            coefficient_table.round(2)
            """
        ),
        code(
            """
            intercept = simple_model.params["Intercept"]
            slope = simple_model.params["distance_miles"]
            print(f"Predicted price at the centre: ${intercept:.0f}")
            print(f"Average price difference per additional mile: ${slope:.0f}")
            """
        ),
        md(
            """
            The slope is an **association in dollars per mile**, not the causal effect of
            moving a hotel. Location quality, star category, ratings, and other features
            differ across hotels too.
            """
        ),
        md("## 4. Fitted values, residuals, and predictions"),
        code(
            """
            vienna["fitted_price"] = simple_model.fittedvalues
            vienna["residual"] = simple_model.resid
            vienna[["price", "fitted_price", "residual"]].head().round(1)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.scatterplot(data=vienna, x="fitted_price", y="residual", alpha=0.65, ax=ax)
            ax.axhline(0, color="black", linewidth=1)
            ax.set(title="Residuals reveal what the line misses", xlabel="Fitted price", ylabel="Residual")
            plt.show()
            """
        ),
        code(
            """
            new_distances = pd.DataFrame({"distance_miles": [0.5, 2.0, 5.0]})
            prediction = simple_model.get_prediction(new_distances).summary_frame(alpha=0.05)
            new_distances.join(prediction).round(1)
            """
        ),
        code(
            """
            vienna.nlargest(5, "residual")[
                ["hotel_id", "price", "distance_miles", "fitted_price", "residual"]
            ].round(1)
            """
        ),
        md(
            """
            **Checkpoint:** A large positive residual means the hotel is more expensive
            than the distance-only model predicts. It does not by itself tell us whether
            the hotel is overpriced; the model ignores hotel quality.

            Continue to Lecture 13, where we add those features deliberately.

            ### Optional extension

            Compare `price ~ distance_miles` with `log_price ~ distance_miles`. Ask how
            the change in outcome scale changes the slope's units and the residual pattern.
            """
        ),
        code(
            """
            log_model = smf.ols("log_price ~ distance_miles", data=vienna).fit(cov_type="HC3")
            pd.DataFrame(
                {"level_model": simple_model.resid, "log_model": log_model.resid}
            ).describe().loc[["mean", "std"]].round(3)
            """
        ),
    ]


def lecture13() -> list:
    return [
        md(
            """
            # Lecture 13: Multiple Regression and Workflow Design

            **Case:** Which Vienna hotels appear inexpensive relative to their location and
            observable quality?

            This extends the simple regression from Lecture 12. We will follow the
            main steps of an empirical analysis:

            - **Understand the data:** establish what one row represents and inspect variable types.
            - **Check for duplicates:** examine repeated rows and hotel IDs before deciding whether they are errors.
            - **Check for missing data:** count missing values and investigate which accommodation types lack ratings.
            - **Summarise the variables:** inspect distributions, ranges, and the number of reviews behind customer ratings.
            - **Define the estimation sample:** decide which observations to retain, document exclusions, and use the same sample across models.
            - **Prepare variables:** construct log price as the outcome for the regressions.
            - **Explore relationships visually:** use scatterplots and boxplots to investigate unusual observations before deciding whether to exclude them.
            - **Estimate and compare models:** add rating and stars to the distance model; follow changes in coefficients and R-squared, and explain what is held constant.
            - **Predict and express uncertainty:** distinguish a confidence interval for mean log price from a prediction interval for one hotel's log price.
            - **Investigate residuals:** identify hotels priced below the model's predictions and discuss what we would need to know before calling them bargains.

            Adapted from Gábor Békés and Gábor Kézdi's advanced hotel-regression materials
            and Chapter 10 case study.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            import statsmodels.formula.api as smf

            sns.set_theme(style="whitegrid")
            """
        ),
        md(
            """
            ## 0. Inspect the data and build the estimation sample

            Each row is one accommodation offer in Vienna for a one-night weekday stay in November
            2017. The preparation script has joined the price and feature tables and
            selected this city and stay period. It has retained all accommodation
            types, missing ratings, and unusual prices. It has not calculated log prices.

            We will add a helper column to `offers` and create named samples as we work.
            First check types, missing values, and identifiers. A numeric hotel ID is a label,
            not a predictor. Repeated hotel IDs in the full source can refer to
            different stays; investigate the observation unit before removing duplicates.
            """
        ),
        code(
            """
            offers = pd.read_csv("../../data/raw/hotels_vienna_preparation.csv")
            offers.info()
            """
        ),
        code(
            """
            print("Rows:", len(offers))
            print("Exact duplicate rows:", offers.duplicated().sum())
            print("Repeated hotel IDs:", offers["hotel_id"].duplicated().sum())
            assert offers["hotel_id"].notna().all()
            assert offers["hotel_id"].is_unique
            offers.isna().sum().rename("missing")
            """
        ),
        md(
            """
            A missing rating means we do not observe a rating; it does not mean zero.
            Count missing ratings by accommodation type before deciding what to do.
            Deleting incomplete observations can change which properties we study.

            **Step 1: create a missing-rating indicator.** `.isna()` returns `True`
            where a rating is missing and `False` where it is observed. Assign this
            result to a new column in `offers`, then inspect it beside the rating.
            """
        ),
        code(
            """
            offers["missing_rating"] = offers["rating"].isna()
            offers[["rating", "missing_rating"]].head(10)
            """
        ),
        md(
            """
            **Step 2: count offers and missing ratings within each accommodation type.**
            `groupby` forms the groups; `agg` calculates the summaries. Each tuple
            names the source column and the operation: `size` counts all rows, while
            `sum` counts missing ratings because `True` contributes 1 and `False`
            contributes 0. The result is a separate table with one row per type.
            """
        ),
        code(
            """
            # Group rows by accommodation type; agg() summarizes each group.
            # Each argument has the form: new_column=("source_column", "operation").
            # The name before = labels a column in the resulting summary table.
            missing_by_accommodation = offers.groupby("accommodation").agg(
                # Create "offers": size counts all rows in each group.
                offers=("hotel_id", "size"),
                # Create "missing_ratings": sum counts True values (True=1, False=0).
                missing_ratings=("missing_rating", "sum"),
            )
            # Show the summary: one row per accommodation type.
            missing_by_accommodation
            """
        ),
        md(
            """
            Our question concerns hotels across all star categories. Count how many
            hotels could enter each model. Adding rating can change the
            estimation sample as well as the specification. We will explicitly use
            one common sample for the three model comparisons below.
            """
        ),
        code(
            """
            hotel_sample = offers.loc[offers["accommodation"].eq("Hotel")].copy()
            required = ["price", "distance_miles", "rating", "stars"]
            pd.Series({
                "Distance-only model": len(hotel_sample.dropna(subset=["price", "distance_miles"])),
                "All candidate predictors": len(hotel_sample.dropna(subset=required)),
            }, name="available_rows")
            """
        ),
        md(
            """
            Keep hotels across all observed star categories. Inspect their distributions
            and missingness before estimation; star category will enter the model as a
            predictor rather than determine which hotels are eligible.

            Read `count` to check completeness and the minimum and maximum to check
            ranges. Also inspect the minimum of `review_count`: how many customer
            reviews support the least-reviewed hotel's rating?
            """
        ),
        code(
            """
            hotel_sample[required + ["review_count"]].describe().round(2)
            """
        ),
        md(
            """
            ### Follow up on the minimum review count

            The minimum `review_count` is 1. This count belongs to the **customer
            rating**, not the star classification. A rating based on one recorded
            review gives us little evidence about typical customer experience.

            Inspect the hotel with one review and note its `hotel_id`, stars, and
            customer rating. Keep this observation in the data. We will return to
            the same ID when we investigate the scatterplot.
            """
        ),
        code(
            """
            # Inspect the hotel whose customer rating is based on one recorded review.
            single_review_hotels = hotel_sample.loc[
                hotel_sample["review_count"].eq(1),
                ["hotel_id", "stars", "rating", "review_count"],
            ]
            single_review_hotels
            """
        ),
        md(
            """
            Use complete observations for the variables appearing in any candidate
            model. `subset=required` makes that decision explicit; missing values in
            unused columns need not exclude a row. Report exclusions even when the
            count is zero. Here one hotel has a missing rating. Complete-case analysis
            does not establish that the retained observations represent properties
            with missing data.
            """
        ),
        code(
            """
            complete_sample = hotel_sample.dropna(subset=required).copy()
            print("Excluded for missing model variables:", len(hotel_sample) - len(complete_sample))
            assert np.isfinite(complete_sample[required]).all().all()
            assert complete_sample["price"].gt(0).all()
            assert complete_sample["distance_miles"].ge(0).all()

            # Create log price
            complete_sample["log_price"] = np.log(complete_sample["price"])
            """
        ),
        md(
            """
            ### Inspect unusual observations in the plots

            Keep all complete hotel observations for the initial analysis. Plot log price
            against ratings and star categories before making any outlier decision.
            The log transformation compresses price differences;
            it does not remove observations or establish that an unusual value is valid.

            The currency discrepancy in the source documentation is recorded in
            `data/README.md`; values here are used without conversion.
            """
        ),
        code(
            """
            print("Hotels in the estimation sample:", len(complete_sample))
            """
        ),
        code(
            """
            fig, axes = plt.subplots(1, 2, figsize=(12, 4))
            sns.scatterplot(data=complete_sample, x="rating", y="log_price", alpha=0.7, ax=axes[0])
            sns.boxplot(data=complete_sample, x="stars", y="log_price", ax=axes[1])
            axes[0].set(title="Ratings and log price", xlabel="Customer rating", ylabel="Log price")
            axes[1].set(title="Log price by stars", xlabel="Stars", ylabel="Log price")
            plt.tight_layout()
            plt.show()
            """
        ),
        md(
            """
            Discuss the plots before estimating:

            - Which points look unusual compared with hotels of similar rating or stars?
            - What would you check in the source before correcting or excluding a value?

            A point beyond a boxplot whisker is a flag for investigation, not proof of
            a data error. A high price may reflect a genuine offer or characteristics
            we do not observe. The supplied data gives us no verified correction or
            exclusion reason, so the main models retain all 253 complete hotels.
            If an investigation supports a later exclusion, document the reason and
            compare the resulting estimates with this full-sample analysis.
            """
        ),
        md(
            """
            ### Return to the review-count check

            Find the unusually low-rated, expensive hotel at the far left of the
            rating–log-price scatterplot. Read its rating from the horizontal axis.
            Could this be the hotel we inspected after the summary table?

            Use the plotted rating of 1.0 to retrieve the record, then compare its
            `hotel_id` with `single_review_hotels`. This lookup is for inspection;
            it does not remove any observations from `complete_sample`.
            """
        ),
        code(
            """
            # The far-left plotted point has a customer rating of 1.0.
            plot_case = complete_sample.loc[
                complete_sample["rating"].eq(1),
                ["hotel_id", "price", "log_price", "distance_miles", "stars", "rating", "review_count"],
            ]
            plot_case.round(2)
            """
        ),
        md(
            """
            The IDs match: **hotel 22164** has five stars, a customer rating of 1.0,
            one recorded review, and price 587. The plotted point is at
            `(rating=1, log_price≈6.38)`; the lookup shows both price and log price.

            The summary table alerted us to a rating supported by only one review;
            the plot showed why that information matters for interpreting the
            price–rating relationship. The rating may be a poor measure of typical
            customer experience, even if it accurately records that review.
            Neither the low review count nor the plotted position establishes a
            recording error or justifies automatic deletion.

            Other unusual points are visible too, including the higher-priced hotels
            with ratings above 4. This example identifies one observation to investigate;
            it is not a rule identifying every outlier. All 253 complete hotels remain
            in the regression sample.
            """
        ),
        md(
            """
            ## 1. Translate the question into model specifications

            Distance is the baseline. Rating and number of stars are observable quality
            measures. We add them in stages so that every change has a substantive reason.
            Enter `stars` as a numeric predictor: each additional star is assumed to
            have the same association with log price, holding distance and rating
            constant. A half-star increment contributes half that log-price difference.
            This is a modeling assumption to discuss using the plot; the next lecture
            introduces separate coefficients for categories.
            All three models use `complete_sample`. Setting `missing="raise"` makes an unexpected
            missing value stop estimation rather than silently change the sample.
            """
        ),
        code(
            """
            model_1 = smf.ols("log_price ~ distance_miles", data=complete_sample, missing="raise").fit(cov_type="HC3")
            model_2 = smf.ols("log_price ~ distance_miles + rating", data=complete_sample, missing="raise").fit(cov_type="HC3")
            model_3 = smf.ols(
                "log_price ~ distance_miles + rating + stars", data=complete_sample, missing="raise"
            ).fit(cov_type="HC3")
            assert model_1.nobs == model_2.nobs == model_3.nobs == len(complete_sample)
            """
        ),
        md(
            """
            ### Follow the coefficients as controls enter

            Put specifications in columns and coefficients in rows so we can read
            each coefficient from left to right. The outcome is log price in every
            column. All models include an intercept, omitted from this display.
            The star coefficient describes one additional star; there is no reference
            category because `stars` enters numerically.
            A dash means that a variable is not included, not that its estimate is zero.
            """
        ),
        code(
            """
            terms = ["distance_miles", "rating", "stars"]
            regression_table = pd.DataFrame({
                "Distance": model_1.params,
                "+ rating": model_2.params,
                "+ stars": model_3.params,
            }).reindex(terms)
            regression_table = regression_table.rename(index={
                "distance_miles": "Distance (per mile)",
                "rating": "Rating (per point)",
                "stars": "Stars (per additional star)",
            })
            regression_table.loc["R-squared"] = [model_1.rsquared, model_2.rsquared, model_3.rsquared]
            regression_table.loc["Adjusted R-squared"] = [
                model_1.rsquared_adj, model_2.rsquared_adj, model_3.rsquared_adj,
            ]
            regression_table.loc["Observations"] = [model_1.nobs, model_2.nobs, model_3.nobs]
            regression_table.round(3).fillna("—")
            """
        ),
        md(
            """
            Read the distance row first. Model 1 describes the price–distance association
            without holding quality measures constant. Model 2 holds rating constant;
            Model 3 also holds the number of stars constant. Does the distance coefficient
            become more or less negative as those controls enter?

            Next follow the rating row. How does its coefficient change when we also
            hold stars constant? A coefficient change shows that the conditional
            association depends on the included variables. It does not by itself
            establish a causal effect or prove that the largest model is correct.

            R-squared describes the share of sample variation in **log price** accounted
            for by each model. On this common sample, adding predictors cannot lower
            ordinary R-squared. Adjusted R-squared also accounts for the number of
            predictors and can fall. Neither measures performance on new hotels;
            Lecture 18 includes a companion notebook on out-of-sample evaluation. Check the observation row
            before attributing a coefficient change to the added controls.
            """
        ),
        code(
            """
            estimates = pd.DataFrame(
                {"estimate": model_3.params, "robust_se": model_3.bse}
            ).loc[terms]
            estimates.round(3)
            """
        ),
        code(
            """
            # Optional: Exact percentage change
            distance_pct = 100 * (np.exp(model_3.params["distance_miles"]) - 1)
            rating_pct = 100 * (np.exp(model_3.params["rating"]) - 1)
            stars_pct = 100 * (np.exp(model_3.params["stars"]) - 1)
            print(f"One additional mile is associated with {distance_pct:.1f}% different price.")
            print(f"One rating point is associated with {rating_pct:.1f}% different price.")
            print(f"One additional star is associated with {stars_pct:.1f}% different price.")
            """
        ),
        md(
            """
            ## 2. Predict log price for one hotel and express uncertainty

            Keep predictions and intervals on the same log-price scale as the model.
            In the table below, `mean` is the predicted mean log price for hotels with
            these features. `mean_ci_lower` and `mean_ci_upper` bound its 95% confidence
            interval. `obs_ci_lower` and `obs_ci_upper` bound a 95% prediction interval
            for one new hotel's log price. `mean_se` is the standard error of the
            predicted mean log price.
            """
        ),
        code(
            """
            proposed_hotel = pd.DataFrame(
                {"distance_miles": [2.5], "rating": [4.2], "stars": [4.0]}
            )
            prediction_log = model_3.get_prediction(proposed_hotel).summary_frame(alpha=0.05)
            prediction_log.round(3)
            """
        ),
        md(
            """
            The confidence interval describes uncertainty about the expected log price
            for hotels with these features. The prediction interval is wider because
            an individual hotel's log price also varies around that mean. The individual
            prediction interval uses a common residual variance across hotels.
            """
        ),
        md(
            """
            ## 3. Use residuals to find candidates—not conclusions

            A residual is observed log price minus fitted log price. A negative
            residual means the hotel is cheaper than the model predicts given its
            distance, rating, and stars. Compare observed and fitted values in log
            units throughout this section.
            """
        ),
        code(
            """
            complete_sample["predicted_log_price"] = model_3.fittedvalues
            complete_sample["residual_log_price"] = model_3.resid
            """
        ),
        code(
            """
            candidates = complete_sample.nsmallest(8, "residual_log_price")[
                ["hotel_id", "log_price", "predicted_log_price", "residual_log_price",
                 "distance_miles", "stars", "rating"]
            ]
            candidates.round(3)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(7, 5))
            sns.scatterplot(data=complete_sample, x="predicted_log_price", y="log_price", alpha=0.65, ax=ax)
            limits = [complete_sample["log_price"].min(), complete_sample["log_price"].max()]
            ax.plot(limits, limits, color="black", linestyle="--")
            ax.set(title="Observed versus predicted log prices",
                   xlabel="Predicted log price", ylabel="Observed log price")
            plt.show()
            """
        ),
        md(
            """
            ## Optional extension: external validity

            Fit the same formula separately in Amsterdam and Barcelona. Compare the
            distance coefficient and prediction error. A stable formula is not guaranteed
            to have stable coefficients in another market. This extension uses the
            prepared three-city extract; its preparation decisions are documented in
            `data/README.md`. That extract contains only three- to four-star properties,
            so these city comparisons concern a narrower population than the main analysis.
            """
        ),
        code(
            """
            hotels = pd.read_csv("../../data/raw/hotels_course.csv")
            city_models = {
                city: smf.ols("log_price ~ distance_miles + rating + stars", data=group).fit()
                for city, group in hotels.query("accommodation == 'Hotel'").groupby("city")
            }
            pd.DataFrame(
                {city: {"distance": model.params["distance_miles"], "adj_r2": model.rsquared_adj}
                 for city, model in city_models.items()}
            ).T.round(3)
            """
        ),
    ]


def lecture14() -> list:
    return [
        md(
            """
            # Lecture 14: Categorical Variables and Interactions

            We build the regression step by step around three questions:

            1. How do prices differ across cities?
            2. How do hotels and apartments differ in price, holding city constant?
            3. Does the price difference between star categories vary by city?

            Each row in `hotels_course.csv` is one accommodation offer from the European
            hotels data. This prepared extract includes hotels and apartments with 3,
            3.5 or 4 stars in all three cities. We use all 821 observations.
            Its preparation and price restriction are documented in `data/README.md`.

            Inspect each comparison visually before estimating it. All models use the
            same observations and HC0 standard errors. Keep prices and comparisons on
            the log scale throughout.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            import statsmodels.formula.api as smf

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            hotels = pd.read_csv("../../data/raw/hotels_course.csv")
            hotels.groupby(["city", "accommodation"]).size()
            """
        ),
        md(
            """
            ## 1. How do prices differ across cities?

            Begin with city alone. Use **Amsterdam** as the reference category. The
            intercept is Amsterdam's mean log price; the other city coefficients are
            differences from that mean. No other characteristics are held constant yet.
            Omitting Amsterdam's indicator does not remove its observations.
            """
        ),
        code(
            """
            sns.boxplot(data=hotels, x="city", y="log_price")
            plt.title("Log price across cities")
            plt.show()
            """
        ),
        code(
            """
            # Compare these means with the intercept and city coefficients below.
            hotels.groupby("city")["log_price"].mean().round(3)
            """
        ),
        code(
            """
            city_model = smf.ols(
                "log_price ~ C(city, Treatment(reference='Amsterdam'))",
                data=hotels, missing="raise",
            ).fit(cov_type="HC0")
            city_model.summary()
            """
        ),
        md(
            """
            ## 2. How do hotels and apartments differ in price?

            Keep city in the model and add accommodation type, using **Apartment** as
            its reference. The Hotel coefficient is now the hotel-apartment log-price
            difference holding city constant. This model assumes that difference is
            the same in every city; distance, rating and stars are not controlled for yet.
            """
        ),
        code(
            """
            # Count hotels and apartments separately in each city.
            pd.crosstab(hotels["city"], hotels["accommodation"])
            """
        ),
        code(
            """
            sns.boxplot(data=hotels, x="accommodation", y="log_price", hue="city")
            plt.legend(title="City", bbox_to_anchor=(1.02, 1), loc="upper left")
            plt.title("Log price by accommodation type and city")
            plt.show()
            """
        ),
        code(
            """
            accommodation_model = smf.ols(
                "log_price ~ C(city, Treatment(reference='Amsterdam'))"
                " + C(accommodation, Treatment(reference='Apartment'))",
                data=hotels, missing="raise",
            ).fit(cov_type="HC0")
            accommodation_model.summary()
            """
        ),
        md(
            """
            How do the city coefficients change when accommodation type enters? What
            does the Hotel coefficient compare with?

            ## 3. Do star-category comparisons differ across cities?

            First inspect the star categories within each city. We will add distance,
            customer rating and star categories to the model, then allow the star
            comparisons to differ by city.
            """
        ),
        code(
            """
            # Count properties in each combination of city and star category.
            pd.crosstab(hotels["city"], hotels["stars"])
            """
        ),
        code(
            """
            sns.boxplot(data=hotels, x="stars", y="log_price", hue="city")
            plt.legend(title="City", bbox_to_anchor=(1.02, 1), loc="upper left")
            plt.title("Log price by stars and city")
            plt.show()
            """
        ),
        md(
            """
            Which city-star groups have few observations? Does the pattern across stars
            look similar in every city?

            ### 3.1 Add the other characteristics, with a common star pattern

            Use **3 stars**, **Amsterdam** and **Apartment** as the reference categories.
            With an intercept, each categorical predictor leaves out one indicator
            column; observations in that category remain in the sample.

            This model allows cities to have different log-price levels but assumes
            the 3.5-versus-3 and 4-versus-3 comparisons are the same across cities.
            Distance and customer rating are the numeric predictors from the previous
            lecture. Each star comparison holds these predictors, accommodation type
            and city constant. `Treatment(reference=...)` names each reference explicitly.
            """
        ),
        code(
            """
            category_model = smf.ols(
                "log_price ~ distance_miles + rating"
                " + C(stars, Treatment(reference=3))"
                " + C(city, Treatment(reference='Amsterdam'))"
                " + C(accommodation, Treatment(reference='Apartment'))",
                data=hotels, missing="raise",
            ).fit(cov_type="HC0")
            category_model.summary()
            """
        ),
        md(
            """
            What does each star coefficient compare with? How do the city coefficients
            differ from the star coefficients?

            The intercept refers to a 3-star apartment in Amsterdam when distance and
            rating are zero. It is not an average price; zero is outside the observed
            rating range.
            """
        ),
        md(
            """
            ### 3.2 Allow the star comparisons to differ by city

            `*` includes both categorical predictors and their interaction. The star
            coefficients now describe comparisons within **Amsterdam**. A city-by-star
            interaction is the difference between that city's star comparison and
            Amsterdam's comparison; add the two coefficients to obtain the comparison
            for Barcelona or Vienna.

            The city coefficients now compare cities specifically at **3 stars**.
            Distance and rating associations remain common across cities. Accommodation type
            is not included in this model.
            """
        ),
        code(
            """
            interaction_model = smf.ols(
                "log_price ~ distance_miles + rating"
                " + C(stars, Treatment(reference=3)) * C(city, Treatment(reference='Amsterdam'))",
                data=hotels, missing="raise",
            ).fit(cov_type="HC0")
            interaction_model.summary()
            """
        ),
        md(
            """
            ## 4. What log prices does the model predict for the observed properties?

            Use each property's recorded city, stars, distance and rating to predict its log
            price. Compare the predictions with the observed log prices.
            """
        ),
        code(
            """
            # Use the fitted model to predict log price for each observed property.
            hotels["predicted_log_price"] = interaction_model.predict(hotels)
            """
        ),
        code(
            """
            # Display observed and predicted log prices alongside the model's predictors.
            hotels[
                ["city", "stars", "distance_miles", "rating", "log_price", "predicted_log_price"]
            ].head(10).round(3)
            """
        ),
        code(
            """
            # Residual = observed minus predicted; positive values mean underprediction.
            hotels["residual_log_price"] = hotels["log_price"] - hotels["predicted_log_price"]

            fig, ax = plt.subplots(figsize=(8, 4))
            sns.scatterplot(
                data=hotels, x="predicted_log_price", y="residual_log_price", alpha=0.6, ax=ax
            )
            # On the zero line, predicted and observed log prices are equal.
            ax.axhline(0, color="black", linestyle="--", linewidth=1)
            ax.set(title="Residuals versus predicted log price", xlabel="Predicted log price",
                   ylabel="Residual (observed minus predicted log price)")
            plt.tight_layout()
            plt.show()
            """
        ),
        md(
            """
            - For which of the displayed properties does the model predict a higher or lower
              log price than we observe?
            - Why can two properties in the same city and star category have different predictions?
            - Are residuals scattered around zero across predicted log prices, or do you see
              a pattern or a change in their spread?

            These predictions are the model's **fitted values**, equivalent to
            `interaction_model.fittedvalues`. They describe the fit to the estimation sample;
            they do not evaluate prediction performance on new data.
            """
        ),
    ]


def lecture15() -> list:
    return [
        md(
            """
            # Lecture 15: Diagnostics and Transformations

            Diagnostics ask where a model is systematically wrong. We use residual plots,
            a heteroskedasticity test, nonlinear terms, robust uncertainty, and influence
            measures. The goal is a justified revision—not a ritual sequence of tests.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            import statsmodels.api as sm
            import statsmodels.formula.api as smf
            from sklearn.metrics import root_mean_squared_error
            from statsmodels.stats.diagnostic import het_breuschpagan

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            hotels = pd.read_csv("../../data/raw/hotels_course.csv")
            vienna = hotels.query("city == 'Vienna' and accommodation == 'Hotel'").copy()
            linear = smf.ols("log_price ~ distance_miles + rating + C(stars)", data=vienna).fit()
            """
        ),
        md("## 1. Look for structure left in the residuals"),
        code(
            """
            diagnostics = vienna.assign(fitted=linear.fittedvalues, residual=linear.resid)
            fig, axes = plt.subplots(1, 2, figsize=(12, 4))
            sns.scatterplot(data=diagnostics, x="fitted", y="residual", alpha=0.65, ax=axes[0])
            axes[0].axhline(0, color="black", linewidth=1)
            sm.qqplot(diagnostics["residual"], line="45", fit=True, ax=axes[1])
            axes[0].set(title="Residuals versus fitted values")
            axes[1].set(title="Normal Q-Q plot")
            plt.tight_layout()
            plt.show()
            """
        ),
        code(
            """
            bp_stat, bp_pvalue, _, _ = het_breuschpagan(linear.resid, linear.model.exog)
            pd.Series({"Breusch-Pagan statistic": bp_stat, "p-value": bp_pvalue}).round(4)
            """
        ),
        md(
            """
            A small p-value is evidence that residual variance changes with the predictors.
            Robust standard errors adjust uncertainty estimates; they do not fix a poor
            conditional-mean specification.
            """
        ),
        code(
            """
            conventional = linear.bse.rename("conventional_se")
            robust = linear.get_robustcov_results(cov_type="HC3")
            robust_se = pd.Series(robust.bse, index=linear.params.index, name="robust_se")
            pd.concat([conventional, robust_se], axis=1).round(4)
            """
        ),
        md("## 2. Test a substantively plausible nonlinear relationship"),
        code(
            """
            quadratic = smf.ols(
                "log_price ~ distance_miles + I(distance_miles ** 2) + rating + C(stars)",
                data=vienna,
            ).fit(cov_type="HC3")
            """
        ),
        code(
            """
            pd.DataFrame(
                {
                    "model": ["linear distance", "quadratic distance"],
                    "aic": [linear.aic, quadratic.aic],
                    "rmse_log": [
                        root_mean_squared_error(vienna["log_price"], linear.fittedvalues),
                        root_mean_squared_error(vienna["log_price"], quadratic.fittedvalues),
                    ],
                }
            ).round(3)
            """
        ),
        code(
            """
            distance_grid = pd.DataFrame(
                {
                    "distance_miles": np.linspace(0.2, 8, 100),
                    "rating": 4.0,
                    "stars": 4.0,
                }
            )
            distance_grid["linear"] = np.exp(linear.predict(distance_grid))
            distance_grid["quadratic"] = np.exp(quadratic.predict(distance_grid))
            """
        ),
        code(
            """
            plot_grid = distance_grid.melt("distance_miles", var_name="model", value_name="predicted_price")
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.lineplot(data=plot_grid, x="distance_miles", y="predicted_price", hue="model", ax=ax)
            ax.set(title="Functional form changes the implied relationship", ylabel="Predicted price")
            plt.show()
            """
        ),
        md("## 3. Back-transform carefully and inspect influence"),
        code(
            """
            smearing = np.mean(np.exp(quadratic.resid))
            vienna["predicted_price"] = np.exp(quadratic.fittedvalues) * smearing
            vienna["price_residual"] = vienna["price"] - vienna["predicted_price"]
            vienna[["price", "predicted_price", "price_residual"]].describe().round(1)
            """
        ),
        code(
            """
            influence = quadratic.get_influence()
            vienna["cooks_distance"] = influence.cooks_distance[0]
            influential = vienna.nlargest(8, "cooks_distance")[
                ["hotel_id", "price", "distance_miles", "rating", "cooks_distance"]
            ]
            influential.round(3)
            """
        ),
        md(
            """
            Influential observations deserve investigation, not automatic deletion. Check
            whether they are errors, unusual but valid cases, or evidence that the model
            misses a relevant feature.

            ## Session 2 reconstruction handoff

            Open `prompts/session02-specification-diagnostics-reconstruction.md`. The audit
            will focus on reference categories, interactions, transformations, residual
            evidence, and whether the generated interpretation overclaims causality.

            ### Optional extension

            Replace the quadratic with `bs(distance_miles, df=4)` from Patsy and compare
            the fitted curve. Greater flexibility must be justified and validated.
            """
        ),
        code(
            """
            spline = smf.ols(
                "log_price ~ bs(distance_miles, df=4) + rating + C(stars)", data=vienna
            ).fit(cov_type="HC3")
            pd.Series({"quadratic_aic": quadratic.aic, "spline_aic": spline.aic}).round(2)
            """
        ),
    ]


def lecture16() -> list:
    return [
        md(
            """
            # Lecture 16: Logistic Regression and Classification

            **Case:** Which characteristics are associated with remaining healthy over the
            next survey wave?

            We distinguish probability modeling from classification. The case follows
            Gábor Békés and Gábor Kézdi's SHARE health materials: start with proportions,
            compare the linear probability model and logit, then evaluate probability
            predictions and decision thresholds.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            import statsmodels.formula.api as smf
            from sklearn.calibration import calibration_curve
            from sklearn.metrics import (
                ConfusionMatrixDisplay, brier_score_loss, classification_report,
                confusion_matrix, log_loss, roc_auc_score, roc_curve,
            )
            from sklearn.model_selection import train_test_split

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            share = pd.read_csv("../../data/raw/share_health_course.csv")
            variables = ["stayshealthy", "smoking", "ever_smoked", "female", "age", "income10", "eduyears", "bmi", "exerc"]
            share[variables].describe().T.round(2)
            """
        ),
        md("## 1. Begin with observed probabilities"),
        code(
            """
            observed = share.groupby("smoking")["stayshealthy"].agg(["mean", "count"])
            observed.index = observed.index.map({0: "Not currently smoking", 1: "Currently smoking"})
            observed.round(3)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.barplot(data=share, x="smoking", y="stayshealthy", errorbar=("ci", 95), ax=ax)
            ax.set(title="Observed probability of staying healthy", xlabel="Current smoker", ylabel="Proportion")
            plt.show()
            """
        ),
        md("## 2. Linear probability model as a transparent baseline"),
        code(
            """
            lpm = smf.ols(
                "stayshealthy ~ smoking + ever_smoked + female + age + income10 + eduyears + bmi + exerc",
                data=share,
            ).fit(cov_type="HC3")
            lpm.summary()
            """
        ),
        code(
            """
            lpm_predictions = lpm.predict(share)
            pd.Series(
                {"minimum": lpm_predictions.min(), "maximum": lpm_predictions.max(), "outside_0_1": ((lpm_predictions < 0) | (lpm_predictions > 1)).sum()}
            ).round(3)
            """
        ),
        md(
            """
            The LPM coefficient is a change in probability units, but the model can predict
            outside zero and one and assumes constant marginal effects. Logit constrains
            predictions to the probability scale.
            """
        ),
        md("## 3. Separate fitting from evaluation"),
        code(
            """
            train, test = train_test_split(
                share, test_size=0.25, random_state=42, stratify=share["stayshealthy"]
            )
            train.shape, test.shape
            """
        ),
        code(
            """
            formula = "stayshealthy ~ smoking + ever_smoked + female + age + income10 + eduyears + bmi + exerc"
            logit = smf.logit(formula, data=train).fit(disp=False)
            logit.summary()
            """
        ),
        code(
            """
            odds_ratios = pd.DataFrame(
                {"odds_ratio": np.exp(logit.params), "ci_low": np.exp(logit.conf_int()[0]), "ci_high": np.exp(logit.conf_int()[1])}
            )
            odds_ratios.loc[["smoking", "ever_smoked", "female", "age", "eduyears"]].round(3)
            """
        ),
        code(
            """
            marginal_effects = logit.get_margeff(at="overall").summary_frame()
            marginal_effects.head(8).round(4)
            """
        ),
        md("## 4. Evaluate probabilities before choosing a threshold"),
        code(
            """
            test = test.copy()
            test["probability"] = logit.predict(test)
            probability_metrics = pd.Series(
                {
                    "Brier score": brier_score_loss(test["stayshealthy"], test["probability"]),
                    "Log loss": log_loss(test["stayshealthy"], test["probability"]),
                    "ROC AUC": roc_auc_score(test["stayshealthy"], test["probability"]),
                }
            )
            probability_metrics.round(3)
            """
        ),
        code(
            """
            fraction_positive, mean_predicted = calibration_curve(
                test["stayshealthy"], test["probability"], n_bins=8, strategy="quantile"
            )
            fig, ax = plt.subplots(figsize=(6, 5))
            ax.plot(mean_predicted, fraction_positive, marker="o", label="Logit")
            ax.plot([0, 1], [0, 1], linestyle="--", color="black", label="Perfect calibration")
            ax.set(xlabel="Mean predicted probability", ylabel="Observed proportion", title="Calibration on test data")
            ax.legend()
            plt.show()
            """
        ),
        md("## 5. Classification requires a decision threshold"),
        code(
            """
            threshold = 0.5
            test["predicted_class"] = (test["probability"] >= threshold).astype(int)
            matrix = confusion_matrix(test["stayshealthy"], test["predicted_class"])
            matrix
            """
        ),
        code(
            """
            ConfusionMatrixDisplay(matrix).plot(cmap="Blues")
            plt.title("Confusion matrix at threshold 0.50")
            plt.show()
            """
        ),
        code(
            """
            pd.DataFrame(
                classification_report(test["stayshealthy"], test["predicted_class"], output_dict=True)
            ).T.round(3)
            """
        ),
        code(
            """
            threshold_rows = []
            for cutoff in [0.3, 0.5, 0.7]:
                predicted = (test["probability"] >= cutoff).astype(int)
                tn, fp, fn, tp = confusion_matrix(test["stayshealthy"], predicted).ravel()
                threshold_rows.append(
                    {"threshold": cutoff, "false_positive_rate": fp / (fp + tn), "true_positive_rate": tp / (tp + fn)}
                )
            pd.DataFrame(threshold_rows).round(3)
            """
        ),
        code(
            """
            false_positive_rate, true_positive_rate, _ = roc_curve(test["stayshealthy"], test["probability"])
            fig, ax = plt.subplots(figsize=(6, 5))
            ax.plot(false_positive_rate, true_positive_rate)
            ax.plot([0, 1], [0, 1], linestyle="--", color="black")
            ax.set(xlabel="False-positive rate", ylabel="True-positive rate", title="ROC curve")
            plt.show()
            """
        ),
        md(
            """
            ## Session 3 reconstruction handoff

            Open `prompts/session03-binary-outcomes-reconstruction.md`. Compare whether the
            generated workflow keeps probability evaluation separate from classification,
            uses the correct outcome in each metric, and distinguishes coefficients, odds
            ratios, marginal effects, and predicted probabilities.

            ### Optional extension

            Assign different costs to false positives and false negatives, calculate the
            total cost at several thresholds, and select a threshold for that decision—not
            because 0.50 is conventional.
            """
        ),
    ]


def airbnb_setup_cells() -> list:
    return [
        code(
            """
            airbnb = pd.read_csv("../../data/raw/airbnb_hackney_course.csv")
            target = "price_eur"
            numeric = ["accommodates", "bedrooms", "bathrooms", "minimum_nights", "number_of_reviews", "review_score"]
            categorical = ["room_type", "property_type", "superhost", "instant_bookable", "kitchen", "wifi", "elevator"]
            features = numeric + categorical
            X = airbnb[features]
            y = airbnb[target]
            """
        ),
        code(
            """
            X_train, X_holdout, y_train, y_holdout = train_test_split(
                X, y, test_size=0.20, random_state=42
            )
            X_train.shape, X_holdout.shape
            """
        ),
    ]


def lecture17() -> list:
    return [
        md(
            """
            # Lecture 17: Multinomial Logit

            **Question.** How do the predicted probabilities of different smoking statuses
            vary with years of education?

            We use the same SHARE teaching extract as in Lecture 16. Each row represents
            one participant and contains baseline characteristics such as smoking status,
            smoking history and years of education. The outcome today is smoking status.

            In Lecture 16, binary logit gave us probabilities for two outcomes. We now
            model three categories without imposing a ranking. This is multinomial logit.
            Ordered logit is a separate model for outcomes with a natural order, such as
            *dissatisfied*, *neutral* and *satisfied*.

            [SHARE case and variable definitions](https://gabors-data-analysis.com/datasets/share-health/)
            """
        ),
        md(
            """
            ## 1. Define the outcome and inspect the sample

            `smoking` records current smoking. The survey item behind `ever_smoked` asks
            about having smoked daily for at least one year. Check both flags together
            before combining them.

            [SHARE Wave 4 questionnaire](https://share-eric.eu/fileadmin/user_upload/Questionnaires/Q-Wave_4/w4_en_capi_main-Generic.pdf#page=49)
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm

            share = pd.read_csv("../../data/raw/share_health_course.csv")
            pd.crosstab(share["smoking"], share["ever_smoked"], margins=True)
            """
        ),
        md(
            """
            We assign everyone who reports current smoking to **Current smoking**. This rule
            also assigns the 22 rows with `smoking = 1` and `ever_smoked = 0`. Among the
            remaining participants, the history flag distinguishes **Past smoking only**
            from **No recorded smoking history**. Both labels refer to the daily-smoking
            history item.
            """
        ),
        code(
            """
            status_labels = {
                0: "No recorded smoking history",
                1: "Past smoking only",
                2: "Current smoking",
            }
            share["smoking_status"] = np.select(
                [share["smoking"].eq(1), share["ever_smoked"].eq(1)],
                [2, 1],
                default=0,
            )
            counts = share["smoking_status"].value_counts().sort_index().rename(index=status_labels)
            pd.DataFrame({"Participants": counts, "Percent": 100 * counts / len(share)}).round(1)
            """
        ),
        md(
            r"""
            ## 2. Compare each outcome with a reference outcome

            Let $x$ be years of education and let $p_0$, $p_1$ and $p_2$ be the
            probabilities of the three outcomes. We use **No recorded smoking history**
            as the reference. The model estimates two scores.

            $$
            \log\!\left(\frac{p_1(x)}{p_0(x)}\right) = \alpha_1 + \beta_1 x = z_1(x),
            \qquad
            \log\!\left(\frac{p_2(x)}{p_0(x)}\right) = \alpha_2 + \beta_2 x = z_2(x).
            $$

            Exponentiating gives $p_1 = e^{z_1}p_0$ and $p_2 = e^{z_2}p_0$. Since
            $p_0+p_1+p_2=1$, the common denominator is $D = 1+e^{z_1}+e^{z_2}$.

            $$
            (p_0, p_1, p_2) = \left(\frac{1}{D},\frac{e^{z_1}}{D},\frac{e^{z_2}}{D}\right).
            $$

            For example, scores $z_1=\log 2$ and $z_2=\log 3$ give weights 1, 2 and 3.
            Divide each by their sum to get probabilities $1/6$, $2/6$ and $3/6$.

            **Connect to last week.** With two categories, there is one score and
            the second category's probability is $e^z/(1+e^z)$, the logistic function.
            """
        ),
        code(
            """
            X = sm.add_constant(share[["eduyears"]])
            result = sm.MNLogit(share["smoking_status"], X).fit(disp=False)
            coefficients = result.params.set_axis(
                [status_labels[1], status_labels[2]], axis="columns"
            )
            coefficients.round(4)
            """
        ),
        md(
            """
            ## 3. Interpret a coefficient

            Read the education coefficient in the **Current smoking** equation as the
            difference in the log of the probability ratio for one additional year of
            education. Exponentiating it gives the factor by which the probability of
            current smoking relative to the probability of no recorded history changes.
            """
        ),
        code(
            """
            education_coefficients = coefficients.loc["eduyears"]
            pd.DataFrame(
                {
                    "Change in log probability ratio": education_coefficients,
                    "Multiplier on probability ratio": np.exp(education_coefficients),
                }
            ).round(4)
            """
        ),
        md(
            """
            The current-smoking coefficient is about −0.031. One additional year of
            education is associated with a factor of about 0.970 on the probability ratio
            for current smoking versus no recorded history, or about a 3.0% lower ratio.
            To interpret changes in the probabilities themselves, evaluate the fitted model.
            """
        ),
        md(
            """
            ## 4. Plot the fitted category probabilities

            Start with a few education levels. Every row gives three probabilities that
            sum to 100%. The curves show fitted associations within the teaching sample.
            """
        ),
        code(
            """
            profiles = pd.DataFrame({"eduyears": [8, 12, 13, 16]})
            probabilities = result.predict(sm.add_constant(profiles)).rename(columns=status_labels)
            probabilities.index = pd.Index(profiles["eduyears"], name="Years of education")
            probabilities.mul(100).assign(Total=100 * probabilities.sum(axis=1)).round(2)
            """
        ),
        code(
            """
            education_min, education_max = share["eduyears"].quantile([0.05, 0.95])
            education_grid = pd.DataFrame(
                {"eduyears": np.linspace(education_min, education_max, 100)}
            )
            fitted_probabilities = result.predict(sm.add_constant(education_grid))
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
            for category, color, linestyle in zip(
                status_labels, ["#0072B2", "#009E73", "#D55E00"], ["-", "--", "-."]
            ):
                ax.plot(
                    education_grid["eduyears"], fitted_probabilities[category],
                    color=color, linestyle=linestyle, linewidth=2, label=status_labels[category],
                )
            ax.set(
                title="Fitted smoking-status probabilities by education",
                xlabel="Years of education (5th to 95th sample percentile)",
                ylabel="Fitted probability",
                ylim=(0, 0.65),
            )
            ax.yaxis.set_major_formatter("{x:.0%}")
            ax.legend(frameon=False, loc="upper left")
            plt.show()
            """
        ),
        md(
            """
            ## 5. Express changes in percentage points

            **One-year difference.** Compare the fitted probabilities at 12 and 13 years
            of education. Subtract the two rows and multiply by 100.
            """
        ),
        code(
            """
            one_year_difference = 100 * (probabilities.loc[13] - probabilities.loc[12])
            one_year_difference.rename("Change from 12 to 13 years (percentage points)").round(3)
            """
        ),
        md(
            """
            **Marginal effects.** The slope of each curve depends on where we evaluate it.
            `overall` calculates each participant’s slope at their own education level and
            then averages. `mean` calculates the slope once at the sample mean education.
            Multiply by 100 to express both in percentage points per year of education.
            """
        ),
        code(
            """
            average_effects = result.get_margeff(at="overall").margeff[0]
            effects_at_mean = result.get_margeff(at="mean").margeff[0]
            effects = 100 * pd.DataFrame(
                {"Average marginal effect": average_effects, "Marginal effect at mean": effects_at_mean},
                index=list(status_labels.values()),
            )
            effects.loc["Sum"] = effects.sum()
            effects.round(3)
            """
        ),
        md(
            """
            The average marginal effect for **Current smoking** is approximately −0.59
            percentage points per year of education. Each column sums to zero because
            the total probability is always one. The one-year difference uses two fitted
            probability values. The marginal effect is the local slope of the curve.

            ### Check your interpretation

            1. What is the reference outcome for the education coefficient in the current-smoking equation?
            2. Why can the probability of the reference outcome change with education even though its score is fixed at zero?
            3. Which result answers how much the fitted probability of current smoking differs between 12 and 13 years of education?

            After live coding, use [the reconstruction worksheet](../../prompts/session06-multinomial-logit-reconstruction.md)
            to audit the outcome coding and interpretation.
            """
        ),
    ]


def validation_resampling() -> list:
    cells = [
        md(
            """
            # Validation and Resampling

            **Case:** How accurately can listing features predict an Airbnb price in
            Hackney?

            We use an untouched holdout set for final evaluation and cross-validation
            within the remaining data for model comparison. The logic follows Gábor's
            used-car cross-validation case and prepares the Airbnb LASSO workflow.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import pandas as pd
            import seaborn as sns
            from sklearn.compose import ColumnTransformer
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import root_mean_squared_error
            from sklearn.model_selection import KFold, cross_validate, train_test_split
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import OneHotEncoder

            sns.set_theme(style="whitegrid")
            """
        ),
    ]
    cells.extend(airbnb_setup_cells())
    cells.extend(
        [
            md(
                """
                The holdout set is now closed. We do not use it to choose variables,
                transformations, or tuning values. Repeatedly checking it would turn it
                into another training set.
                """
            ),
            code(
                """
                airbnb[[target] + numeric].describe().T.round(1)
                """
            ),
            code(
                """
                airbnb[features].isna().sum().sort_values(ascending=False).head(8)
                """
            ),
            md("## 1. Build reproducible preprocessing"),
            code(
                """
                numeric_pipe = Pipeline([("impute", SimpleImputer(strategy="median"))])
                categorical_pipe = Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent")),
                        ("encode", OneHotEncoder(handle_unknown="ignore")),
                    ]
                )
                preprocess = ColumnTransformer(
                    [("numeric", numeric_pipe, numeric), ("categorical", categorical_pipe, categorical)]
                )
                """
            ),
            code(
                """
                rich_model = Pipeline(
                    [("preprocess", preprocess), ("model", LinearRegression())]
                )
                """
            ),
            md("## 2. Compare a small baseline with the richer model"),
            code(
                """
                baseline_features = ["accommodates"]
                baseline = Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="median")),
                        ("model", LinearRegression()),
                    ]
                )
                """
            ),
            code(
                """
                cv = KFold(n_splits=5, shuffle=True, random_state=42)
                baseline_scores = cross_validate(
                    baseline, X_train[baseline_features], y_train, cv=cv,
                    scoring="neg_root_mean_squared_error", return_train_score=True,
                )
                rich_scores = cross_validate(
                    rich_model, X_train, y_train, cv=cv,
                    scoring="neg_root_mean_squared_error", return_train_score=True,
                )
                """
            ),
            code(
                """
                folds = pd.DataFrame(
                    {
                        "fold": range(1, 6),
                        "baseline_rmse": -baseline_scores["test_score"],
                        "rich_rmse": -rich_scores["test_score"],
                    }
                )
                folds.round(2)
                """
            ),
            code(
                """
                folds[["baseline_rmse", "rich_rmse"]].agg(["mean", "std"]).round(2)
                """
            ),
            code(
                """
                plot_folds = folds.melt("fold", var_name="model", value_name="rmse")
                fig, ax = plt.subplots(figsize=(8, 4))
                sns.pointplot(data=plot_folds, x="fold", y="rmse", hue="model", ax=ax)
                ax.set(title="Performance varies across validation folds", ylabel="RMSE (EUR)")
                plt.show()
                """
            ),
            md("## 3. Evaluate the chosen workflow once"),
            code(
                """
                rich_model.fit(X_train, y_train)
                holdout_prediction = rich_model.predict(X_holdout)
                holdout_rmse = root_mean_squared_error(y_holdout, holdout_prediction)
                print(f"Final holdout RMSE: EUR {holdout_rmse:.2f}")
                """
            ),
            code(
                """
                holdout_results = pd.DataFrame({"observed": y_holdout, "predicted": holdout_prediction})
                fig, ax = plt.subplots(figsize=(6, 5))
                sns.scatterplot(data=holdout_results, x="predicted", y="observed", alpha=0.6, ax=ax)
                ax.plot([20, 400], [20, 400], linestyle="--", color="black")
                ax.set(title="Final holdout predictions")
                plt.show()
                """
            ),
            md(
                """
                **Checkpoint:** Cross-validation estimates variation in performance across
                plausible training samples. The untouched holdout answers a different
                question: how did the selected workflow perform on data it never influenced?

                Continue to the Lecture 18 regularization notebook, where regularization
                is tuned within the same training data and evaluated on the same
                untouched holdout definition.

                ### Optional extension

                Repeat the comparison for `log(price_eur)`. Back-transform the predictions
                and evaluate RMSE in euros, not on the log scale alone.
                """
            ),
        ]
    )
    return cells


def lecture18() -> list:
    cells = [
        md(
            """
            # Lecture 18: Regularization and Pipelines

            Ridge and LASSO control model flexibility by shrinking coefficients. Their
            tuning parameter must be selected inside cross-validation, while all imputing,
            scaling, and encoding are fitted anew in each training fold. This follows
            Gábor's Airbnb LASSO case with an explicit scikit-learn pipeline.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            from sklearn.compose import ColumnTransformer
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import Lasso, Ridge
            from sklearn.metrics import root_mean_squared_error
            from sklearn.model_selection import GridSearchCV, KFold, train_test_split
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import OneHotEncoder, StandardScaler

            sns.set_theme(style="whitegrid")
            """
        ),
    ]
    cells.extend(airbnb_setup_cells())
    cells.extend(
        [
            md("## 1. Put every learned transformation inside the pipeline"),
            code(
                """
                numeric_pipe = Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="median")),
                        ("scale", StandardScaler()),
                    ]
                )
                categorical_pipe = Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent")),
                        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
                    ]
                )
                preprocess = ColumnTransformer(
                    [("numeric", numeric_pipe, numeric), ("categorical", categorical_pipe, categorical)]
                )
                """
            ),
            code(
                """
                ridge_pipeline = Pipeline(
                    [("preprocess", preprocess), ("model", Ridge())]
                )
                lasso_pipeline = Pipeline(
                    [("preprocess", preprocess), ("model", Lasso(max_iter=20_000))]
                )
                """
            ),
            md("## 2. Tune on training data only"),
            code(
                """
                cv = KFold(n_splits=5, shuffle=True, random_state=42)
                ridge_search = GridSearchCV(
                    ridge_pipeline,
                    {"model__alpha": np.logspace(-2, 3, 10)},
                    cv=cv,
                    scoring="neg_root_mean_squared_error",
                    n_jobs=-1,
                )
                ridge_search.fit(X_train, y_train)
                """
            ),
            code(
                """
                lasso_search = GridSearchCV(
                    lasso_pipeline,
                    {"model__alpha": np.logspace(-2, 2, 10)},
                    cv=cv,
                    scoring="neg_root_mean_squared_error",
                    n_jobs=-1,
                )
                lasso_search.fit(X_train, y_train)
                """
            ),
            code(
                """
                tuning_summary = pd.DataFrame(
                    {
                        "model": ["Ridge", "LASSO"],
                        "best_alpha": [ridge_search.best_params_["model__alpha"], lasso_search.best_params_["model__alpha"]],
                        "cv_rmse": [-ridge_search.best_score_, -lasso_search.best_score_],
                    }
                )
                tuning_summary.round(3)
                """
            ),
            code(
                """
                ridge_path = pd.DataFrame(ridge_search.cv_results_)
                lasso_path = pd.DataFrame(lasso_search.cv_results_)
                fig, ax = plt.subplots(figsize=(8, 5))
                ax.plot(ridge_path["param_model__alpha"].astype(float), -ridge_path["mean_test_score"], marker="o", label="Ridge")
                ax.plot(lasso_path["param_model__alpha"].astype(float), -lasso_path["mean_test_score"], marker="o", label="LASSO")
                ax.set_xscale("log")
                ax.set(xlabel="Regularization strength (alpha)", ylabel="Cross-validated RMSE", title="Tune by validation performance")
                ax.legend()
                plt.show()
                """
            ),
            md("## 3. Inspect shrinkage and sparsity"),
            code(
                """
                best_lasso = lasso_search.best_estimator_
                feature_names = best_lasso.named_steps["preprocess"].get_feature_names_out()
                lasso_coefficients = pd.Series(
                    best_lasso.named_steps["model"].coef_, index=feature_names, name="coefficient"
                )
                lasso_coefficients.sort_values(key=abs, ascending=False).head(15).round(2)
                """
            ),
            code(
                """
                pd.Series(
                    {
                        "total coefficients": len(lasso_coefficients),
                        "exactly zero": (lasso_coefficients == 0).sum(),
                    }
                )
                """
            ),
            md("## 4. Select by cross-validation, evaluate once on holdout"),
            code(
                """
                searches = {"Ridge": ridge_search, "LASSO": lasso_search}
                selected_name = min(searches, key=lambda name: -searches[name].best_score_)
                selected_model = searches[selected_name].best_estimator_
                holdout_prediction = selected_model.predict(X_holdout)
                holdout_rmse = root_mean_squared_error(y_holdout, holdout_prediction)
                print(f"Selected model: {selected_name}")
                print(f"Untouched holdout RMSE: EUR {holdout_rmse:.2f}")
                """
            ),
            code(
                """
                holdout_results = pd.DataFrame({"observed": y_holdout, "predicted": holdout_prediction})
                holdout_results.assign(error=lambda frame: frame["observed"] - frame["predicted"]).describe().round(1)
                """
            ),
            md(
                """
                ## Session 4 reconstruction handoff

                Open `prompts/session04-validation-regularization-reconstruction.md`. Treat
                the generated code as suspect until you verify the split order, the scope
                of preprocessing, the tuning data, the metric sign, and the one-time use of
                the holdout set.

                ### Optional extension

                Add Elastic Net with both `alpha` and `l1_ratio` in the search grid. Explain
                why the larger grid increases computation and why the holdout still must
                not guide either hyperparameter.
                """
            ),
        ]
    )
    return cells


def lecture19() -> list:
    return [
        md(
            """
            # Lecture 19: PCA and Clustering

            **Case:** Can several dimensions of management practice be summarized, and do
            firms form useful descriptive groups?

            The management-index and PCA material adapts Gábor's World Management Survey
            feature-engineering lecture. K-means is an extension. Both methods are
            unsupervised: no outcome is used while fitting them.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import numpy as np
            import pandas as pd
            import seaborn as sns
            from sklearn.cluster import KMeans
            from sklearn.decomposition import PCA
            from sklearn.metrics import silhouette_score
            from sklearn.preprocessing import StandardScaler

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            wms = pd.read_csv("../../data/raw/wms_course.csv")
            practices = ["operations", "monitor", "target", "people"]
            wms[practices + ["management", "employees"]].describe().T.round(2)
            """
        ),
        md("## 1. Construct a transparent management index"),
        code(
            """
            wms["management_index"] = wms[practices].mean(axis=1)
            wms[["management_index", "management"]].corr().round(3)
            """
        ),
        code(
            """
            fig, axes = plt.subplots(1, 2, figsize=(12, 4))
            sns.histplot(wms["management_index"], bins=25, ax=axes[0])
            sns.scatterplot(data=wms, x="management_index", y="management", alpha=0.35, ax=axes[1])
            axes[0].set(title="Constructed management index")
            axes[1].set(title="Constructed and published measures")
            plt.tight_layout()
            plt.show()
            """
        ),
        md("## 2. Standardize before variance- and distance-based methods"),
        code(
            """
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(wms[practices])
            pd.DataFrame(X_scaled, columns=practices).agg(["mean", "std"]).round(2)
            """
        ),
        md("## 3. PCA constructs weighted combinations"),
        code(
            """
            pca = PCA()
            scores = pca.fit_transform(X_scaled)
            explained = pd.DataFrame(
                {"component": range(1, 5), "variance_share": pca.explained_variance_ratio_, "cumulative": np.cumsum(pca.explained_variance_ratio_)}
            )
            explained.round(3)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.barplot(data=explained, x="component", y="variance_share", color="steelblue", ax=ax)
            ax.set(title="Variance explained by each component", ylabel="Share of variance")
            plt.show()
            """
        ),
        code(
            """
            loadings = pd.DataFrame(
                pca.components_.T,
                index=practices,
                columns=[f"PC{i}" for i in range(1, 5)],
            )
            loadings.round(3)
            """
        ),
        code(
            """
            wms[["pc1", "pc2"]] = scores[:, :2]
            wms[["management_index", "pc1", "pc2"]].corr().round(3)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            points = ax.scatter(wms["pc1"], wms["pc2"], c=np.log(wms["employees"]), cmap="viridis", alpha=0.55)
            ax.set(title="Firms in principal-component space", xlabel="PC1 score", ylabel="PC2 score")
            fig.colorbar(points, ax=ax, label="Log employees")
            plt.show()
            """
        ),
        md("## 4. Use k-means as a descriptive grouping tool"),
        code(
            """
            candidates = []
            for k in range(2, 7):
                labels = KMeans(n_clusters=k, n_init=20, random_state=42).fit_predict(X_scaled)
                candidates.append({"k": k, "silhouette": silhouette_score(X_scaled, labels)})
            candidate_scores = pd.DataFrame(candidates)
            candidate_scores.round(3)
            """
        ),
        code(
            """
            best_k = int(candidate_scores.loc[candidate_scores["silhouette"].idxmax(), "k"])
            kmeans = KMeans(n_clusters=best_k, n_init=20, random_state=42)
            wms["cluster"] = kmeans.fit_predict(X_scaled)
            print(f"Selected k by silhouette score: {best_k}")
            """
        ),
        code(
            """
            profile = wms.groupby("cluster")[practices + ["management_index", "employees"]].agg(["mean", "count"])
            profile.round(2)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.scatterplot(data=wms, x="pc1", y="pc2", hue="cluster", palette="tab10", alpha=0.6, ax=ax)
            ax.set(title="K-means groups shown in PCA space")
            plt.show()
            """
        ),
        md(
            """
            Cluster numbers are arbitrary, and a short label is only a description of this
            sample. Calling a cluster “high-performing” would require an outcome and a
            separate analysis; k-means did not establish performance or causality.

            ## Session 5 reconstruction handoff

            Open `prompts/session05-unsupervised-reconstruction.md`. Audit whether the LLM
            standardizes before PCA and k-means, distinguishes loadings from scores, keeps
            outcomes out of fitting, and avoids invented cluster narratives.

            ### Optional extension

            Compare country-level means of PC1 and the transparent management index. Ask
            whether their substantive conclusions agree and what sample-composition
            differences could affect the comparison.
            """
        ),
    ]


def lecture20() -> list:
    return [
        md(
            """
            # Lecture 20: Regression Trees

            **Case:** Predict the price of a used Toyota Camry from its age and features.

            The sequence follows Gábor's Chapter 15 CART case: begin with age alone, read a
            small tree, compare it with a linear model, expose overfitting, then tune a
            multiple-feature tree and evaluate it on untouched data.
            """
        ),
        code(
            """
            import matplotlib.pyplot as plt
            import pandas as pd
            import seaborn as sns
            from sklearn.compose import ColumnTransformer
            from sklearn.inspection import permutation_importance
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import root_mean_squared_error
            from sklearn.model_selection import GridSearchCV, KFold, train_test_split
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import OneHotEncoder
            from sklearn.tree import DecisionTreeRegressor, plot_tree

            sns.set_theme(style="whitegrid")
            """
        ),
        code(
            """
            cars = pd.read_csv("../../data/raw/used_cars_course.csv")
            cars[["price", "age", "odometer_10k_miles"]].describe().T.round(1)
            """
        ),
        md("## 1. Compare a linear relationship with a shallow tree"),
        code(
            """
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.regplot(data=cars, x="age", y="price", lowess=True, scatter_kws={"alpha": 0.55}, ax=ax)
            ax.set(title="Used-car price and age", ylabel="Price (USD)")
            plt.show()
            """
        ),
        code(
            """
            train, test = train_test_split(cars, test_size=0.25, random_state=42)
            age_tree = DecisionTreeRegressor(max_depth=2, min_samples_leaf=20, random_state=42)
            age_tree.fit(train[["age"]], train["price"])
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(12, 6))
            plot_tree(age_tree, feature_names=["age"], filled=True, rounded=True, ax=ax)
            ax.set_title("A depth-two regression tree")
            plt.show()
            """
        ),
        code(
            """
            example_ages = pd.DataFrame({"age": [2, 5, 8, 12, 16]})
            example_ages["tree_prediction"] = age_tree.predict(example_ages)
            example_ages.round(0)
            """
        ),
        code(
            """
            age_linear = LinearRegression().fit(train[["age"]], train["price"])
            age_comparison = pd.Series(
                {
                    "linear_test_rmse": root_mean_squared_error(test["price"], age_linear.predict(test[["age"]])),
                    "tree_test_rmse": root_mean_squared_error(test["price"], age_tree.predict(test[["age"]])),
                }
            )
            age_comparison.round(0)
            """
        ),
        md("## 2. Add features through a reproducible pipeline"),
        code(
            """
            target = "price"
            numeric = ["age", "odometer_10k_miles", "dealer"]
            categorical = ["condition", "cylinders", "drive", "area", "trim"]
            features = numeric + categorical
            X_train, y_train = train[features], train[target]
            X_test, y_test = test[features], test[target]
            """
        ),
        code(
            """
            preprocess = ColumnTransformer(
                [
                    ("numeric", "passthrough", numeric),
                    ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
                ]
            )
            unrestricted = Pipeline(
                [("preprocess", preprocess), ("model", DecisionTreeRegressor(random_state=42))]
            )
            unrestricted.fit(X_train, y_train)
            """
        ),
        code(
            """
            pd.Series(
                {
                    "training_rmse": root_mean_squared_error(y_train, unrestricted.predict(X_train)),
                    "test_rmse": root_mean_squared_error(y_test, unrestricted.predict(X_test)),
                }
            ).round(0)
            """
        ),
        md(
            """
            A very small training error paired with a much larger test error is evidence of
            overfitting. We restrict the tree using hyperparameters chosen by
            cross-validation—not by looking repeatedly at the test set.
            """
        ),
        md("## 3. Tune complexity on the training data"),
        code(
            """
            tree_pipeline = Pipeline(
                [("preprocess", preprocess), ("model", DecisionTreeRegressor(random_state=42))]
            )
            parameter_grid = {
                "model__max_depth": [2, 3, 4, 5, 7, None],
                "model__min_samples_leaf": [5, 10, 20, 35],
            }
            cv = KFold(n_splits=5, shuffle=True, random_state=42)
            search = GridSearchCV(
                tree_pipeline, parameter_grid, cv=cv,
                scoring="neg_root_mean_squared_error", n_jobs=-1,
            )
            search.fit(X_train, y_train)
            """
        ),
        code(
            """
            results = pd.DataFrame(search.cv_results_)
            results[["param_model__max_depth", "param_model__min_samples_leaf", "mean_test_score"]].assign(
                cv_rmse=lambda frame: -frame["mean_test_score"]
            ).nsmallest(8, "cv_rmse").round(1)
            """
        ),
        code(
            """
            best_tree = search.best_estimator_
            test_prediction = best_tree.predict(X_test)
            print(search.best_params_)
            print(f"Cross-validated training RMSE: {-search.best_score_:.0f}")
            print(f"Untouched test RMSE: {root_mean_squared_error(y_test, test_prediction):.0f}")
            """
        ),
        md("## 4. Interpret the selected tree cautiously"),
        code(
            """
            transformed_names = best_tree.named_steps["preprocess"].get_feature_names_out()
            fitted_tree = best_tree.named_steps["model"]
            importance = pd.Series(fitted_tree.feature_importances_, index=transformed_names)
            importance.sort_values(ascending=False).head(12).round(3)
            """
        ),
        code(
            """
            permutation = permutation_importance(
                best_tree, X_test, y_test, n_repeats=20, random_state=42,
                scoring="neg_root_mean_squared_error",
            )
            pd.Series(permutation.importances_mean, index=features).sort_values(ascending=False).round(2)
            """
        ),
        code(
            """
            fig, ax = plt.subplots(figsize=(16, 8))
            plot_tree(
                fitted_tree, feature_names=transformed_names,
                filled=True, rounded=True, max_depth=3, ax=ax,
            )
            ax.set_title("Top levels of the tuned regression tree")
            plt.show()
            """
        ),
        md(
            """
            Feature importance describes the fitted prediction rule, not a causal effect.
            Correlated features can substitute for one another, and impurity-based
            importance can favor variables offering many possible split points.

            ## Regression-tree reconstruction

            Open `prompts/session06-tree-reconstruction.md`. Audit the generated split
            logic, stopping criteria, validation design, metric, feature-importance claims,
            and use of the test set.

            ### Optional extension: cost-complexity pruning

            Obtain the pruning path from the training data, select several candidate
            `ccp_alpha` values, and compare them by cross-validation. This is post-pruning;
            `max_depth` and `min_samples_leaf` are pre-pruning controls.
            """
        ),
        code(
            """
            transformed_train = best_tree.named_steps["preprocess"].transform(X_train)
            pruning_path = DecisionTreeRegressor(random_state=42).cost_complexity_pruning_path(
                transformed_train, y_train
            )
            pd.Series(pruning_path.ccp_alphas).describe(percentiles=[0.5, 0.75, 0.9, 0.95]).round(3)
            """
        ),
    ]


NOTEBOOKS = {
    "lectures/lecture00-intro/word_vector_arithmetic.ipynb": word_vector_arithmetic,
    "lectures/lecture12-simple-linear-regression/simple_linear_regression.ipynb": lecture12,
    "lectures/lecture13-multiple-regression-workflow/multiple_regression_workflow.ipynb": lecture13,
    "lectures/lecture14-categorical-variables-interactions/categorical_variables_interactions.ipynb": lecture14,
    "lectures/lecture15-diagnostics-transformations/diagnostics_transformations.ipynb": lecture15,
    "lectures/lecture16-logistic-regression/logistic_regression.ipynb": lecture16,
    "lectures/lecture17-multinomial-logit/multinomial_logit.ipynb": lecture17,
    "lectures/lecture18-regularization-pipelines/validation_resampling.ipynb": validation_resampling,
    "lectures/lecture18-regularization-pipelines/regularization_pipelines.ipynb": lecture18,
    "lectures/lecture19-unsupervised-learning/unsupervised_learning.ipynb": lecture19,
    "lectures/lecture20-regression-tree/regression_tree.ipynb": lecture20,
}


def main() -> None:
    for path, builder in NOTEBOOKS.items():
        write_notebook(path, builder())


if __name__ == "__main__":
    main()
