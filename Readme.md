# Karnataka Crop Advisor

Karnataka Crop Advisor is a machine learning project that recommends a crop from selected soil, climate, season, and Karnataka region inputs. It has a Streamlit web interface, a FastAPI prediction service, and a Random Forest classifier trained on the Karnataka crop dataset.

The project is intended as a learning and decision-support tool. A model recommendation should be considered alongside local soil tests, weather conditions, water availability, and advice from agricultural experts.

## Project features

- Collects nitrogen (N), phosphorus (P), potassium (K), temperature, humidity, soil pH, rainfall, soil type, season, and region.
- Sends the submitted field data to a local FastAPI endpoint as UTF-8 JSON.
- Applies the same category encoding and numeric scaling used during training.
- Returns one of the crop labels learned by the classifier.
- Includes a responsive Streamlit interface and a full exploratory data analysis report.

## Data and exploratory analysis

The source dataset is the [Karnataka Crop Dataset for ML Models on Kaggle](https://www.kaggle.com/datasets/rmeghaganesh/karnataka-crop-dataset-for-ml-models). The local CSV is `Dataset/karnataka_crop_dataset_V2.csv`.

The supplied dataset contains **21,960 rows** and 12 columns:

| Column | Meaning |
| --- | --- |
| `N`, `P`, `K` | Soil nutrient measurements |
| `temperature`, `humidity`, `ph`, `rainfall` | Climate and soil measurements |
| `soil_type`, `season`, `region` | Categorical field information |
| `district` | District name; excluded from the model features |
| `label` | Crop class to predict |

There are 39 crop labels, four regions, six soil types, and three seasons in this file. The label counts are uneven (from 200 to 1,200 rows per label). The CSV has no missing cells or exact duplicate rows.

Selected numeric summaries from the CSV:

| Measurement | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Nitrogen (N) | 15.00 | 76.98 | 279.78 |
| Phosphorus (P) | 20.00 | 43.00 | 99.95 |
| Potassium (K) | 15.02 | 68.52 | 199.99 |
| Temperature (°C) | 15.01 | 26.48 | 37.99 |
| Humidity (%) | 30.01 | 65.02 | 95.00 |
| pH | 4.53 | 6.45 | 8.00 |
| Rainfall (mm) | 53.74 | 283.49 | 3,678.95 |

### Full EDA report

The profiling report contains interactive summaries and charts for the dataset, including variable distributions, correlations, missing-value checks, and category frequencies:

[Open the full crop dataset EDA report](crop-recomendation-analysis.html)

The HTML report is stored in this repository as a self-contained file. Download it and open it in a modern browser if GitHub or another Markdown viewer does not display it inline.

## Application flow

```mermaid
flowchart LR
    A[User enters field conditions] --> B[Streamlit frontend]
    B -->|POST JSON /predict_crop| C[FastAPI backend]
    C --> D[Encode categories and scale measurements]
    D --> E[Random Forest model]
    E --> F[Decode crop label]
    F -->|JSON prediction| B
```

The API accepts `nitrogen`, `phosphorus`, and `potassium` from the frontend, then maps them to the model's `N`, `P`, and `K` feature names. Region, soil type, and season are encoded using `LabelEncoder`. Numeric measurements are standardized with `StandardScaler`. The predicted integer class is translated back to its crop name before the response is returned.

## Repository layout

```text
.
├── backend.py                           # FastAPI API and inference preprocessing
├── frontend.py                          # Streamlit user interface
├── train.py                             # Downloads data, trains/evaluates the model
├── requirement.txt                      # Python dependencies
├── Dataset/
│   └── karnataka_crop_dataset_V2.csv    # Training and inference reference data
├── Models/
│   └── randomforest-model.pkl           # Generated model artifact
├── crop-recomendation-analysis.html     # Full YData Profiling EDA report
└── Karnataka_Crop_Dataset.ipynb         # Dataset exploration notebook
```

The Random Forest pickle is ignored by Git in this project. Generate it locally before starting the API.

## Setup and run

Use Python 3.10 or later. From the project directory, create and activate a virtual environment.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirement.txt
```

If PowerShell blocks activation, run the commands using `.venv\Scripts\python.exe` instead of activating the environment.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirement.txt
```

### Train the model

Run training from the project root:

```bash
python train.py
```

`train.py` downloads the Kaggle dataset with `kagglehub`, removes `district`, label-encodes the categorical input and output columns, scales the seven numeric columns, and makes a 70/30 train/test split using `random_state=42`. It trains a `RandomForestClassifier`, prints accuracy, weighted precision, weighted recall, weighted F1, a confusion matrix, and a classification report, then saves `Models/randomforest-model.pkl`.

Training requires internet access for the KaggleHub download. If the download requires Kaggle credentials in your environment, configure Kaggle access before running the script. The report printed by training is for that run; this README does not claim a fixed model score.

### Start the backend and frontend

Open two terminals in the project root, with the virtual environment active in each.

Terminal 1 — FastAPI:

```bash
uvicorn backend:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2 — Streamlit:

```bash
streamlit run frontend.py
```

Open the local Streamlit URL printed in the terminal. The API's interactive documentation is available at `http://127.0.0.1:8000/docs` while the backend is running.

## Prediction API

The frontend calls `POST http://127.0.0.1:8000/predict_crop` with a JSON body like:

```json
{
  "nitrogen": 80.0,
  "phosphorus": 40.0,
  "potassium": 60.0,
  "temperature": 26.0,
  "humidity": 65.0,
  "ph": 6.5,
  "rainfall": 280.0,
  "region": "Malnad",
  "soil_type": "Loamy",
  "season": "Kharif"
}
```

Successful response:

```json
{
  "predicted_crop": "rice"
}
```

The model response depends on all submitted values. Unsupported category values are rejected by the backend.

## Security and deployment notes

- The UI serializes input as JSON and uses a request timeout. Returned crop names are displayed as text through Streamlit components.
- The backend is configured for local development. It has no authentication or rate limiting, so do not expose it directly to the public internet without adding appropriate access controls and deployment protections.
- Python pickle files can execute code when loaded. Only load model artifacts you generated yourself or obtained from a trusted source.
- The model is a statistical recommendation based on the provided dataset; it does not account for every farm-specific condition or guarantee crop yield.

## Credits

Developed by **K Dhyana Samaga**.

- Dataset: [Karnataka Crop Dataset for ML Models — Kaggle](https://www.kaggle.com/datasets/rmeghaganesh/karnataka-crop-dataset-for-ml-models)
- Developer: [KDhyanaSamaga on GitHub](https://github.com/KDhyanaSamaga)
