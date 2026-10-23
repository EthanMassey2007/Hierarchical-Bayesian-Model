import os
import re
import unicodedata
import warnings

import arviz as az
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pymc as pm
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=FutureWarning)


# =========================================================
# Configuration
# =========================================================
DATA_START_YEAR = 2017
DATA_END_YEAR = 2023

MAKE_PLOTS = True
SAVE_OUTPUTS = False
RUN_TRAIN_TEST_EVALUATION = True

TRAIN_START_YEAR = 2017
TRAIN_END_YEAR = 2022
TEST_START_YEAR = 2023
TEST_END_YEAR = 2023

DRAWS = 300
TUNE = 600
CHAINS = 4
CORES = 4
TARGET_ACCEPT = 0.98
RANDOM_SEED = 42

BASE_COVARIATES = [
    "rainfall_lag",
    "humidity_lag",
    "temperature_lag",
    "idhm",
    "log_cases_lag",
]

LAGGED_WEATHER_COVARIATES = [
    "rainfall",
    "humidity",
    "temperature",
]

INTERPOLATED_COVARIATES = [
    "humidity",
    "temperature",
]
INTERPOLATION_LIMIT_WEEKS = 8


# =========================================================
# Paths
# =========================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.environ.get("HBM_PROJECT_DIR")
if BASE_DIR:
    BASE_DIR = os.path.abspath(BASE_DIR)
else:
    candidate = SCRIPT_DIR
    while candidate and candidate != os.path.dirname(candidate):
        if os.path.exists(os.path.join(candidate, "data", "complete_combined_datasets.csv")):
            BASE_DIR = candidate
            break
        candidate = os.path.dirname(candidate)
    if BASE_DIR is None:
        raise FileNotFoundError("Could not find project root. Set HBM_PROJECT_DIR to the project directory.")
_analysis_config = pd.read_csv(os.path.join(BASE_DIR, "config", "manuscript_analysis.csv"))
if len(_analysis_config) != 1:
    raise ValueError("Expected one manuscript configuration")
WEATHER_LAG_WEEKS = int(_analysis_config.iloc[0]["weather_lag_weeks"])
CASE_LAG_WEEKS = int(_analysis_config.iloc[0]["case_lag_weeks"])

DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
COMBINED_FILE = os.path.join(DATA_DIR, "complete_combined_datasets.csv")


# =========================================================
# Helpers
# =========================================================
def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    return df


def normalize_name(name):
    if pd.isna(name):
        return np.nan

    name = str(name).strip().lower()
    name = re.sub(r"/[a-z]{2}$", "", name)
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r"\s+", " ", name).strip()
    return name


def source_week_dates(df):
    if "source_week_start" not in df:
        raise ValueError("Rebuild the source-aligned panel first")
    dates = pd.to_datetime(df["source_week_start"], errors="raise")
    jan4 = pd.to_datetime(df["year"].astype(int).astype(str) + "-01-04")
    expected = jan4 - pd.to_timedelta((jan4.dt.weekday + 1) % 7, unit="D")
    expected += pd.to_timedelta((df["week"].astype(int) - 1) * 7, unit="D")
    if dates.isna().any() or not dates.equals(expected):
        raise ValueError("Source dates disagree with epidemiological week keys")
    return dates


def compute_metrics(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    wape = float(np.sum(np.abs(y_true - y_pred)) / max(np.sum(np.abs(y_true)), 1e-9))
    accuracy_pct = max(0.0, 100.0 * (1.0 - wape))

    sst = float(np.sum((y_true - y_true.mean()) ** 2))
    sse = float(np.sum((y_true - y_pred) ** 2))
    r2 = float(1.0 - sse / sst) if sst > 0 else np.nan

    return {
        "mae": mae,
        "rmse": rmse,
        "wape": wape,
        "accuracy_pct": accuracy_pct,
        "r2": r2,
    }


def da_mean(x):
    return float(np.asarray(x).mean())


def summarize_diagnostics(trace):
    rhat = az.rhat(trace)
    ess_bulk = az.ess(trace, method="bulk")
    ess_tail = az.ess(trace, method="tail")

    variables = ["beta", "alpha_municipio", "sigma_municipio"]
    return {
        "mean_rhat": float(np.mean([da_mean(rhat[v]) for v in variables])),
        "mean_ess_bulk": float(np.mean([da_mean(ess_bulk[v]) for v in variables])),
        "mean_ess_tail": float(np.mean([da_mean(ess_tail[v]) for v in variables])),
    }


def interpolate_weather_covariates(df: pd.DataFrame, label: str):
    df = df.sort_values(["municipio", "date"]).copy()
    missing_before = df[INTERPOLATED_COVARIATES].isna().sum()

    interpolated_groups = []
    for _, group in df.groupby("municipio", sort=False):
        group = group.sort_values("date").copy()
        for col in INTERPOLATED_COVARIATES:
            time_series = group.set_index("date")[col]
            group[col] = time_series.interpolate(
                method="time",
                limit=INTERPOLATION_LIMIT_WEEKS,
                limit_area="inside",
            ).to_numpy()
        interpolated_groups.append(group)

    df = pd.concat(interpolated_groups, ignore_index=True)

    df["humidity"] = df["humidity"].clip(lower=0, upper=100)
    df["temperature"] = df["temperature"].clip(lower=0, upper=45)

    missing_after = df[INTERPOLATED_COVARIATES].isna().sum()
    filled = missing_before - missing_after
    print(f"{label} interpolation filled values:")
    for col in INTERPOLATED_COVARIATES:
        print(
            f"  {col}: filled {int(filled[col])}, "
            f"remaining missing {int(missing_after[col])}"
        )

    return df, {
        f"{label}_{col}_filled": int(filled[col])
        for col in INTERPOLATED_COVARIATES
    }


def add_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["municipio", "date"]).reset_index(drop=True)

    weather_lookup = df[["municipio", "date", *LAGGED_WEATHER_COVARIATES]].rename(
        columns={col: f"{col}_lag" for col in LAGGED_WEATHER_COVARIATES}
    )
    weather_lookup["date"] = weather_lookup["date"] + pd.to_timedelta(
        WEATHER_LAG_WEEKS,
        unit="W",
    )
    weather_lookup["weather_lag_source_date"] = weather_lookup[
        "date"
    ] - pd.to_timedelta(WEATHER_LAG_WEEKS, unit="W")
    df = df.merge(
        weather_lookup,
        on=["municipio", "date"],
        how="left",
        validate="one_to_one",
    )

    expected_weather_source_date = df["date"] - pd.to_timedelta(
        WEATHER_LAG_WEEKS,
        unit="W",
    )
    rows_with_weather_lag = df["weather_lag_source_date"].notna()
    invalid_weather_lag_rows = df[
        rows_with_weather_lag
        & (
            (df["weather_lag_source_date"] != expected_weather_source_date)
            | (df["weather_lag_source_date"] >= df["date"])
        )
    ]
    if not invalid_weather_lag_rows.empty:
        raise ValueError(
            "Weather lag leakage check failed: at least one lagged weather value "
            "does not come from the same municipality at a strictly earlier "
            "expected date."
        )

    case_lookup = df[["municipio", "date", "cases"]].rename(
        columns={"cases": "cases_lag"}
    )
    case_lookup["date"] = case_lookup["date"] + pd.to_timedelta(
        CASE_LAG_WEEKS,
        unit="W",
    )
    case_lookup["cases_lag_source_date"] = case_lookup["date"] - pd.to_timedelta(
        CASE_LAG_WEEKS,
        unit="W",
    )
    df = df.merge(
        case_lookup,
        on=["municipio", "date"],
        how="left",
        validate="one_to_one",
    )

    expected_case_source_date = df["date"] - pd.to_timedelta(CASE_LAG_WEEKS, unit="W")
    rows_with_case_lag = df["cases_lag"].notna()
    invalid_case_lag_rows = df[
        rows_with_case_lag
        & (
            (df["cases_lag_source_date"] != expected_case_source_date)
            | (df["cases_lag_source_date"] >= df["date"])
        )
    ]
    if not invalid_case_lag_rows.empty:
        raise ValueError(
            "Case lag leakage check failed: at least one lagged case value does "
            "not come from the same municipality at a strictly earlier expected "
            "date."
        )

    df["log_cases_lag"] = np.log1p(df["cases_lag"])
    return df


# =========================================================
# Data preparation
# =========================================================
def build_model_dataframe(*, apply_interpolation=True, apply_lags=True) -> pd.DataFrame:
    df = clean_columns(pd.read_csv(COMBINED_FILE))
    original_rows = len(df)

    df["municipio"] = df["municipio"].apply(normalize_name)

    numeric_cols = ["year", "week", "cases", "idhm", *LAGGED_WEATHER_COVARIATES]
    if "population" in df.columns:
        numeric_cols.append("population")

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    core_required = ["municipio", "year", "week", "cases"]
    rows_before_core_drop = len(df)
    df = df.dropna(subset=core_required).copy()
    core_drop_count = rows_before_core_drop - len(df)

    df["year"] = df["year"].astype(int)
    df["week"] = df["week"].astype(int)

    rows_before_year_filter = len(df)
    df = df[(df["year"] >= DATA_START_YEAR) & (df["year"] <= DATA_END_YEAR)].copy()
    year_filter_drop_count = rows_before_year_filter - len(df)

    df["date"] = source_week_dates(df)
    rows_before_date_drop = len(df)
    df = df.dropna(subset=["date"]).copy()
    date_drop_count = rows_before_date_drop - len(df)

    df = df.sort_values(["municipio", "date"]).reset_index(drop=True)
    if apply_interpolation:
        df, _ = interpolate_weather_covariates(df, "full-data")
    if apply_lags:
        df = add_lag_features(df)

    rows_before_covariate_drop = len(df)
    if apply_lags:
        df = df.dropna(subset=BASE_COVARIATES).copy()
        covariate_drop_count = rows_before_covariate_drop - len(df)
    else:
        covariate_drop_count = 0

    df["cases"] = df["cases"].clip(lower=0).astype(int)
    df = df.sort_values(["municipio", "date"]).reset_index(drop=True)

    print("Missing-data handling: rows with NaN in required fields are dropped.")
    print(f"Original rows: {original_rows}")
    print(f"Dropped missing municipio/year/week/cases: {core_drop_count}")
    print(f"Dropped outside {DATA_START_YEAR}-{DATA_END_YEAR}: {year_filter_drop_count}")
    print(f"Dropped invalid source week dates: {date_drop_count}")
    if apply_interpolation:
        print(
            "Interpolated humidity and temperature with municipality-level linear "
            f"temporal interpolation, limit={INTERPOLATION_LIMIT_WEEKS} week(s), "
            "internal gaps only."
        )
    else:
        print("Interpolation deferred; missing covariates retained for split-specific handling.")
    if apply_lags:
        print(
            f"Lagged cases by exactly {CASE_LAG_WEEKS} calendar week(s) "
            "within each municipality, using only strictly earlier dates."
        )
        print(
            f"Lagged weather covariates {LAGGED_WEATHER_COVARIATES} by exactly "
            f"{WEATHER_LAG_WEEKS} calendar week(s) within each municipality."
        )
        print(f"Dropped missing covariates {BASE_COVARIATES}: {covariate_drop_count}")
    else:
        print("Lag construction deferred for split-specific handling.")
    print("Model rows:", len(df))
    print("Municipios:", df["municipio"].nunique())
    print("Years:", sorted(df["year"].unique().tolist()))
    print("Covariates:", BASE_COVARIATES)

    return df


# =========================================================
# Model
# =========================================================
def prepare_arrays(
    df: pd.DataFrame,
    *,
    municipio_levels=None,
    week_levels=None,
    year_levels=None,
    scaler=None,
    allow_unseen_years=False,
):
    df = df.copy()

    if municipio_levels is None:
        municipio_levels = sorted(df["municipio"].unique().tolist())
    if week_levels is None:
        week_levels = sorted(df["week"].unique().tolist())
    if year_levels is None:
        year_levels = sorted(df["year"].unique().tolist())

    municipio_to_idx = {municipio: idx for idx, municipio in enumerate(municipio_levels)}
    df["municipio_idx"] = df["municipio"].map(municipio_to_idx)

    week_to_idx = {week: idx for idx, week in enumerate(week_levels)}
    df["week_idx"] = df["week"].map(week_to_idx)

    year_to_idx = {year: idx for idx, year in enumerate(year_levels)}
    df["year_idx"] = df["year"].map(year_to_idx)

    missing_municipios = sorted(df.loc[df["municipio_idx"].isna(), "municipio"].unique())
    missing_weeks = sorted(df.loc[df["week_idx"].isna(), "week"].unique())
    missing_years = sorted(df.loc[df["year_idx"].isna(), "year"].unique())

    if missing_municipios:
        raise ValueError(f"Unseen municipalities in evaluation data: {missing_municipios}")
    if missing_weeks:
        raise ValueError(f"Unseen weeks in evaluation data: {missing_weeks}")
    if missing_years and not allow_unseen_years:
        raise ValueError(f"Unseen years in evaluation data: {missing_years}")

    # Future/unseen years are encoded as -1 and handled as a zero year effect at
    # prediction time. This avoids learning or sampling a test-year random effect.
    if allow_unseen_years:
        df["year_idx"] = df["year_idx"].fillna(-1)

    df[["municipio_idx", "week_idx", "year_idx"]] = df[
        ["municipio_idx", "week_idx", "year_idx"]
    ].astype(int)

    if scaler is None:
        scaler = StandardScaler()
        X = scaler.fit_transform(df[BASE_COVARIATES].to_numpy(dtype=float))
    else:
        X = scaler.transform(df[BASE_COVARIATES].to_numpy(dtype=float))

    return {
        "df": df,
        "X": X,
        "y": df["cases"].to_numpy(dtype=int),
        "municipio_idx": df["municipio_idx"].to_numpy(dtype=int),
        "week_idx": df["week_idx"].to_numpy(dtype=int),
        "year_idx": df["year_idx"].to_numpy(dtype=int),
        "municipios": municipio_levels,
        "week_levels": week_levels,
        "year_levels": year_levels,
        "scaler": scaler,
    }


def fit_model(inputs):
    coords = {
        "obs_id": np.arange(len(inputs["y"])),
        "covariate": BASE_COVARIATES,
        "municipio": inputs["municipios"],
        "week": inputs["week_levels"],
        "year": inputs["year_levels"],
    }

    with pm.Model(coords=coords) as model:
        X = pm.Data("X", inputs["X"], dims=("obs_id", "covariate"))
        municipio_idx = pm.Data("municipio_idx", inputs["municipio_idx"], dims="obs_id")
        week_idx = pm.Data("week_idx", inputs["week_idx"], dims="obs_id")
        year_idx = pm.Data("year_idx", inputs["year_idx"], dims="obs_id")

        intercept = pm.Normal("intercept", mu=0, sigma=2)
        beta = pm.Normal("beta", mu=0, sigma=1, dims="covariate")

        sigma_municipio = pm.Exponential("sigma_municipio", 1.0)
        alpha_municipio_raw = pm.Normal(
            "alpha_municipio_raw",
            mu=0,
            sigma=1,
            dims="municipio",
        )
        alpha_municipio = pm.Deterministic(
            "alpha_municipio",
            alpha_municipio_raw * sigma_municipio,
            dims="municipio",
        )

        sigma_week = pm.Exponential("sigma_week", 1.0)
        week_effect = pm.Normal("week_effect", mu=0, sigma=sigma_week, dims="week")

        sigma_year = pm.Exponential("sigma_year", 1.0)
        year_effect = pm.Normal("year_effect", mu=0, sigma=sigma_year, dims="year")

        eta = (
            intercept
            + alpha_municipio[municipio_idx]
            + week_effect[week_idx]
            + year_effect[year_idx]
            + pm.math.dot(X, beta)
        )
        mu = pm.Deterministic("mu", pm.math.exp(eta), dims="obs_id")

        alpha_nb = pm.Exponential("alpha_nb", 1.0)
        pm.NegativeBinomial(
            "cases",
            mu=mu,
            alpha=alpha_nb,
            observed=inputs["y"],
            dims="obs_id",
        )

        trace = pm.sample(
            draws=DRAWS,
            tune=TUNE,
            chains=CHAINS,
            cores=CORES,
            target_accept=TARGET_ACCEPT,
            random_seed=RANDOM_SEED,
            return_inferencedata=True,
        )
        posterior_predictive = pm.sample_posterior_predictive(
            trace,
            var_names=["cases"],
            random_seed=RANDOM_SEED,
            return_inferencedata=False,
        )

    return model, trace, posterior_predictive


def posterior_expected_cases(trace, inputs):
    posterior = trace.posterior.stack(sample=("chain", "draw"))

    intercept = posterior["intercept"].transpose("sample").values
    beta = posterior["beta"].transpose("covariate", "sample").values
    alpha_municipio = posterior["alpha_municipio"].transpose("municipio", "sample").values
    week_effect = posterior["week_effect"].transpose("week", "sample").values
    year_effect = posterior["year_effect"].transpose("year", "sample").values

    year_contribution = np.zeros((len(inputs["year_idx"]), len(intercept)))
    seen_year_mask = inputs["year_idx"] >= 0
    if seen_year_mask.any():
        year_contribution[seen_year_mask, :] = year_effect[
            inputs["year_idx"][seen_year_mask],
            :,
        ]

    eta = (
        intercept[None, :]
        + alpha_municipio[inputs["municipio_idx"], :]
        + week_effect[inputs["week_idx"], :]
        + year_contribution
        + inputs["X"] @ beta
    )
    return np.exp(eta).mean(axis=1)


def run_train_test_evaluation(df: pd.DataFrame):
    raw_train_df = df[
        (df["year"] >= TRAIN_START_YEAR) & (df["year"] <= TRAIN_END_YEAR)
    ].copy()
    raw_test_df = df[
        (df["year"] >= TEST_START_YEAR) & (df["year"] <= TEST_END_YEAR)
    ].copy()

    if raw_train_df.empty:
        raise ValueError("Training split is empty. Check TRAIN_START_YEAR/TRAIN_END_YEAR.")
    if raw_test_df.empty:
        raise ValueError("Testing split is empty. Check TEST_START_YEAR/TEST_END_YEAR.")

    train_df, _ = interpolate_weather_covariates(raw_train_df, "train")
    test_df, _ = interpolate_weather_covariates(raw_test_df, "test")

    featured_df = add_lag_features(
        pd.concat([train_df, test_df], ignore_index=True)
    )
    rows_before_covariate_drop = len(featured_df)
    featured_df = featured_df.dropna(subset=BASE_COVARIATES).copy()
    dropped_missing_covariates = rows_before_covariate_drop - len(featured_df)

    train_df = featured_df[
        (featured_df["year"] >= TRAIN_START_YEAR)
        & (featured_df["year"] <= TRAIN_END_YEAR)
    ].copy()
    test_df = featured_df[
        (featured_df["year"] >= TEST_START_YEAR)
        & (featured_df["year"] <= TEST_END_YEAR)
    ].copy()

    test_start_date = test_df["date"].min()
    test_rows_before_lag_leak_filter = len(test_df)
    test_df = test_df[test_df["cases_lag_source_date"] < test_start_date].copy()
    dropped_test_lag_rows = test_rows_before_lag_leak_filter - len(test_df)

    if train_df.empty:
        raise ValueError("Training split is empty. Check TRAIN_START_YEAR/TRAIN_END_YEAR.")
    if test_df.empty:
        raise ValueError(
            "Testing split is empty after removing rows whose lagged cases come "
            "from inside the held-out test period."
        )

    municipio_levels = sorted(train_df["municipio"].unique().tolist())
    week_levels = sorted(train_df["week"].unique().tolist())
    year_levels = sorted(train_df["year"].unique().tolist())

    print("\nTrain/test evaluation split:")
    print(f"Train years: {TRAIN_START_YEAR}-{TRAIN_END_YEAR}, rows: {len(train_df)}")
    print(f"Test years: {TEST_START_YEAR}-{TEST_END_YEAR}, rows: {len(test_df)}")
    print("No-leakage policy: encoders and scaler are fit on training data only.")
    print("No-leakage policy: interpolation is applied separately to train and test.")
    print(
        "No-leakage policy: test rows whose lagged cases come from inside the "
        f"test period were dropped ({dropped_test_lag_rows} rows)."
    )
    print("Unseen test years use a zero year effect, not a learned test-year effect.")
    print(f"Dropped missing covariates after lag construction: {dropped_missing_covariates}")

    train_inputs = prepare_arrays(
        train_df,
        municipio_levels=municipio_levels,
        week_levels=week_levels,
        year_levels=year_levels,
    )
    test_inputs = prepare_arrays(
        test_df,
        municipio_levels=municipio_levels,
        week_levels=week_levels,
        year_levels=year_levels,
        scaler=train_inputs["scaler"],
        allow_unseen_years=True,
    )

    _, train_trace, train_posterior_predictive = fit_model(train_inputs)

    train_pred_mean = train_posterior_predictive["cases"].mean(axis=(0, 1))
    test_pred_mean = posterior_expected_cases(train_trace, test_inputs)

    train_metrics = compute_metrics(train_inputs["y"], train_pred_mean)
    test_metrics = compute_metrics(test_inputs["y"], test_pred_mean)

    print("\nTrain metrics:")
    for key, value in train_metrics.items():
        print(f"{key}: {value:.4f}")

    print("\nTest metrics:")
    for key, value in test_metrics.items():
        print(f"{key}: {value:.4f}")

    if SAVE_OUTPUTS:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        metrics_path = os.path.join(
            OUTPUT_DIR,
            "base_model_lag_cases_weather_interpolation_train_test_metrics.csv",
        )
        predictions_path = os.path.join(
            OUTPUT_DIR,
            "base_model_lag_cases_weather_interpolation_test_predictions.csv",
        )

        metrics_df = pd.DataFrame(
            [
                {"split": "train", **train_metrics},
                {"split": "test", **test_metrics},
            ]
        )
        metrics_df.to_csv(metrics_path, index=False)

        test_output_df = test_inputs["df"][
            ["municipio", "year", "week", "date", "cases"]
        ].copy()
        test_output_df["predicted_cases"] = test_pred_mean
        test_output_df.to_csv(predictions_path, index=False)

        print(f"\nSaved train/test metrics to: {metrics_path}")
        print(f"Saved test predictions to: {predictions_path}")


def main():
    df = build_model_dataframe(apply_interpolation=True, apply_lags=True)
    inputs = prepare_arrays(df)
    _, trace, posterior_predictive = fit_model(inputs)

    pred_mean = posterior_predictive["cases"].mean(axis=(0, 1))
    metrics = compute_metrics(inputs["y"], pred_mean)
    diagnostics = summarize_diagnostics(trace)

    print("\nModel metrics:")
    for key, value in metrics.items():
        print(f"{key}: {value:.4f}")

    print("\nDiagnostics:")
    for key, value in diagnostics.items():
        print(f"{key}: {value:.4f}")

    print("\nPosterior summary:")
    print(
        az.summary(
            trace,
            var_names=[
                "intercept",
                "beta",
                "sigma_municipio",
                "sigma_week",
                "sigma_year",
                "alpha_nb",
            ],
        )
    )

    if SAVE_OUTPUTS:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        metrics_path = os.path.join(
            OUTPUT_DIR,
            "base_model_lag_cases_weather_interpolation_metrics.csv",
        )
        predictions_path = os.path.join(
            OUTPUT_DIR,
            "base_model_lag_cases_weather_interpolation_predictions.csv",
        )

        pd.DataFrame([{**metrics, **diagnostics}]).to_csv(metrics_path, index=False)

        output_df = inputs["df"][["municipio", "year", "week", "date", "cases"]].copy()
        output_df["predicted_cases"] = pred_mean
        output_df.to_csv(predictions_path, index=False)

        print(f"\nSaved metrics to: {metrics_path}")
        print(f"Saved predictions to: {predictions_path}")

    if MAKE_PLOTS:
        plt.figure(figsize=(8, 8))
        plt.scatter(inputs["y"], pred_mean, alpha=0.2)
        line_min = min(float(inputs["y"].min()), float(pred_mean.min()))
        line_max = max(float(inputs["y"].max()), float(pred_mean.max()))
        plt.plot([line_min, line_max], [line_min, line_max], "r--")
        plt.xlabel("Actual cases")
        plt.ylabel("Posterior predictive mean cases")
        plt.title(
            "Lagged-cases + lagged-weather + interpolation model: actual vs predicted"
        )
        plt.tight_layout()
        plt.show()

    if RUN_TRAIN_TEST_EVALUATION:
        evaluation_df = build_model_dataframe(apply_interpolation=False, apply_lags=False)
        run_train_test_evaluation(evaluation_df)


if __name__ == "__main__":
    main()
