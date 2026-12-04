# CardioPredict-ML

I built a Flask app that estimates the likelihood of heart disease from 11 profile inputs. The backend uses logistic regression with one-hot encoding for categorical features. Numeric features stay in their original units.

## Run locally

Open PowerShell in the project folder and run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open [CardioPredict-ML](http://127.0.0.1:5000/), select **Load sample**, then select **Run prediction**.

## Model results

The model achieved **89.13% accuracy**, correctly classifying **164 of 184** profiles in the held-out test set. The dataset was split 80/20 using a stratified split with random seed 42.

| Class | Precision | Recall | F1 score | Support |
| --- | ---: | ---: | ---: | ---: |
| No heart disease (0) | 0.8875 | 0.8659 | 0.8765 | 82 |
| Heart disease (1) | 0.8942 | 0.9118 | 0.9029 | 102 |
| Macro average | 0.8909 | 0.8888 | 0.8897 | 184 |
| Weighted average | 0.8912 | 0.8913 | 0.8912 | 184 |

The app is for educational use.

## Frontend screenshots

**Desktop form and result**

![CardioPredict-ML desktop form showing a sample prediction](docs/screenshots/desktop.png)

**Mobile result**

![CardioPredict-ML prediction panel on mobile](docs/screenshots/mobile-result.png)
