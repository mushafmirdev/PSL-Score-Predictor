**PSL First Innings Score Predictor**

A small Flask app that predicts Pakistan Super League (PSL) first-innings scores using a scikit-learn pipeline (preprocessing + RandomForestRegressor). The repository includes the trained model artifact, the training notebook, the cleaned dataset, and a single-page prediction UI.

**Repository**
- **`app/app.py`**: Flask application serving the prediction UI and prediction logic.
- **`app/templates/index.html`**: Jinja2 template — main frontend with form, results panel and sidebar glossary.
- **`app.py`**: Root launcher to run the Flask app from the project root.
- **`model/random_forest_score_predictor.pkl`**: Serialized scikit-learn Pipeline (preprocessor + estimator). May be retrained on first run if incompatible.
- **`data/PSL_1st_Inning_Clean.csv`**: Cleaned dataset used for training and fallback retraining.
- **`notebooks/psl_score_prediction.ipynb`**: Notebook used to build and evaluate the pipeline and save the model.

**Requirements**
- Python 3.9+ (recommend 3.10 or 3.11).
- Install dependencies:

```bash
python -m pip install -r requirements.txt
```

**Quick setup**
- (Optional) Create and activate a virtual environment:

```bash
python -m venv venv
# Windows PowerShell
venv\Scripts\Activate.ps1
# Windows cmd
venv\Scripts\activate.bat
```
- Install dependencies as shown above.

**Run (development)**
- From project root run the provided launcher:

```bash
python app.py
```

- Or run the app directly from the `app` folder:

```bash
cd app
python app.py
```

- The Flask dev server listens on http://127.0.0.1:5000 by default.

**Model notes & resiliency**
- The app expects the model artifact at `model/random_forest_score_predictor.pkl`.
- If the saved pickle cannot be unpickled (commonly due to scikit-learn version incompatibilities), the app will automatically retrain the same pipeline from `data/PSL_1st_Inning_Clean.csv` and overwrite the model file with a compatible pickle. This makes the app resilient but may take time on first-run.
- To force retrain manually, delete the model file and restart the app:

```powershell
del model\random_forest_score_predictor.pkl
python app.py
```

**Re-training / Reproducibility**
- Use the training notebook: [notebooks/psl_score_prediction.ipynb](notebooks/psl_score_prediction.ipynb).
- Running the notebook end-to-end will produce a new `model/random_forest_score_predictor.pkl` compatible with the scikit-learn version used in that environment.

**Important compatibility note**
- Pickle files produced by scikit-learn are not guaranteed backward or forward compatible across major versions. For stable deployments, pin the `scikit-learn` version in `requirements.txt` to match the environment used to create the artifact.

**Deployment suggestions (small-scale production)**
- Replace the Flask development server with a production WSGI server:
  - Linux: `gunicorn --bind 0.0.0.0:8000 app.app:app`
  - Windows: use `waitress` or host behind IIS/NGINX with a WSGI server.
- Pin package versions in `requirements.txt` (including `scikit-learn` and `pandas`).
- Move large CSS/JS into `app/static/` and serve them as static assets.
- Add logging, environment configuration (use `FLASK_ENV` and a `.env` file), and basic input validation.

**Troubleshooting**
- If predictions fail with unpickling errors, see the model notes above (delete the model file or recreate the artifact using the notebook).
- If the frontend does not appear, ensure you ran `python app.py` from the project root or `cd app` before running. The repository includes a root-level `app.py` launcher to simplify this.

**Files of interest**
- [app/app.py](app/app.py)
- [app/templates/index.html](app/templates/index.html)
- [model/random_forest_score_predictor.pkl](model/random_forest_score_predictor.pkl)
- [data/PSL_1st_Inning_Clean.csv](data/PSL_1st_Inning_Clean.csv)
- [notebooks/psl_score_prediction.ipynb](notebooks/psl_score_prediction.ipynb)

**Next steps (optional)**
- Add a `Dockerfile` and `docker-compose.yml` for containerized deployment.
- Add a small WSGI entrypoint (factory) for easier production serving.
- Add unit tests for `app/app.py` prediction logic and input validation.

**License & attribution**
- This repository contains code and data derived from project coursework. Add a license file if you plan to open-source the project.

---

Generated on May 23, 2026.
