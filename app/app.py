import os
import pickle

import pandas as pd
from flask import Flask, render_template, request
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(BASE_DIR, os.pardir))
DATA_PATH = os.path.join(PROJECT_DIR, "data", "PSL_1st_Inning_Clean.csv")
MODEL_PATH = os.path.join(PROJECT_DIR, "model", "random_forest_score_predictor.pkl")
TARGET_COLUMN = "score"
NUMERIC_FEATURES = ["Over Number", "Ball Number", "current_run", "run_rate", "wickets_left", "runs_till_5_over"]
CATEGORICAL_FEATURES = ["venue", "Team", "Opposition"]


def load_dataset():
    if not os.path.exists(DATA_PATH):
        return pd.DataFrame()

    dataset = pd.read_csv(DATA_PATH)
    return dataset.drop(columns=["Unnamed: 0"], errors="ignore")


def load_model():
    if not os.path.exists(MODEL_PATH):
        return train_and_cache_model()

    try:
        with open(MODEL_PATH, "rb") as model_file:
            return pickle.load(model_file)
    except Exception:
        return train_and_cache_model()


def train_and_cache_model():
    if dataset.empty:
        return None

    training_frame = dataset.dropna(subset=NUMERIC_FEATURES + CATEGORICAL_FEATURES + [TARGET_COLUMN])
    if training_frame.empty:
        return None

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ],
        remainder="passthrough",
    )

    features = training_frame.drop(columns=[TARGET_COLUMN])
    target = training_frame[TARGET_COLUMN]
    train_features, _, train_target, _ = train_test_split(features, target, test_size=0.2, random_state=42)

    trained_model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)),
        ]
    )
    trained_model.fit(train_features, train_target)

    with open(MODEL_PATH, "wb") as model_file:
        pickle.dump(trained_model, model_file)

    return trained_model


def build_choices(series):
    values = series.dropna().astype(str).unique().tolist()
    return sorted(values, key=str.lower)


app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))

dataset = load_dataset()
model = load_model()
dataset_rows = len(dataset)

venue_choices = build_choices(dataset["venue"]) if "venue" in dataset else []
team_choices = build_choices(dataset["Team"]) if "Team" in dataset else []
opposition_choices = build_choices(dataset["Opposition"]) if "Opposition" in dataset else []

numeric_fields = NUMERIC_FEATURES
default_values = {}
for field in numeric_fields:
    if field in dataset and not dataset.empty:
        default_values[field] = round(float(dataset[field].median()), 2)
    else:
        default_values[field] = 0

score_summary = {}
if not dataset.empty:
    for field in numeric_fields:
        if field in dataset:
            score_summary[field] = {
                "min": round(float(dataset[field].min()), 2),
                "max": round(float(dataset[field].max()), 2),
            }


@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None
    form_values = {
        "venue": venue_choices[0] if venue_choices else "",
        "team": team_choices[0] if team_choices else "",
        "opposition": opposition_choices[0] if opposition_choices else "",
        "over_number": default_values.get("Over Number", 0),
        "ball_number": default_values.get("Ball Number", 0),
        "current_run": default_values.get("current_run", 0),
        "run_rate": default_values.get("run_rate", 0),
        "wickets_left": default_values.get("wickets_left", 0),
        "runs_till_5_over": default_values.get("runs_till_5_over", 0),
    }

    if request.method == "POST":
        try:
            form_values = {
                "venue": request.form.get("venue", form_values["venue"]),
                "team": request.form.get("team", form_values["team"]),
                "opposition": request.form.get("opposition", form_values["opposition"]),
                "over_number": int(float(request.form.get("over_number", form_values["over_number"]))),
                "ball_number": int(float(request.form.get("ball_number", form_values["ball_number"]))),
                "current_run": float(request.form.get("current_run", form_values["current_run"])),
                "run_rate": float(request.form.get("run_rate", form_values["run_rate"])),
                "wickets_left": float(request.form.get("wickets_left", form_values["wickets_left"])),
                "runs_till_5_over": float(request.form.get("runs_till_5_over", form_values["runs_till_5_over"])),
            }

            if model is None:
                error = "Trained model not found in the model folder."
            else:
                input_frame = pd.DataFrame(
                    [
                        {
                            "venue": form_values["venue"],
                            "Team": form_values["team"],
                            "Opposition": form_values["opposition"],
                            "Over Number": form_values["over_number"],
                            "Ball Number": form_values["ball_number"],
                            "current_run": form_values["current_run"],
                            "run_rate": form_values["run_rate"],
                            "wickets_left": form_values["wickets_left"],
                            "runs_till_5_over": form_values["runs_till_5_over"],
                        }
                    ]
                )
                prediction = round(float(model.predict(input_frame)[0]))
        except (TypeError, ValueError):
            error = "Please enter valid numeric values for the match state."

    return render_template(
        "index.html",
        prediction=prediction,
        error=error,
        model_ready=model is not None,
        venue_choices=venue_choices,
        team_choices=team_choices,
        opposition_choices=opposition_choices,
        form_values=form_values,
        default_values=default_values,
        score_summary=score_summary,
        dataset_rows=dataset_rows,
    )


if __name__ == "__main__":
    app.run(debug=True)
