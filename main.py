from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import numpy as np

app = FastAPI(
    title="API de Predição de Diabetes",
    description="Serve um modelo de classificação binária treinado no dataset Pima Indians Diabetes.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

modelo = joblib.load("modelo_final_diabetes.joblib")

CLASSES = ["Sem Diabetes", "Com Diabetes"]
FEATURES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]
# Zeros nessas colunas são clinicamente impossíveis — replicar o mesmo tratamento do treinamento
COLS_ZEROS_INVALIDOS = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]


class EntradaDiabetes(BaseModel):
    Pregnancies: int
    Glucose: float
    BloodPressure: float
    SkinThickness: float
    Insulin: float
    BMI: float
    DiabetesPedigreeFunction: float
    Age: int


@app.get("/")
def info_modelo():
    return {
        "modelo": "Classificador de Diabetes (Pima Indians Dataset)",
        "algoritmo": "Pipeline scikit-learn (SimpleImputer + StandardScaler + Classificador)",
        "classes": {0: CLASSES[0], 1: CLASSES[1]},
        "features_esperadas": FEATURES,
    }


@app.post("/predict")
def predict(entrada: EntradaDiabetes):
    try:
        dados = pd.DataFrame([entrada.model_dump()])
        dados[COLS_ZEROS_INVALIDOS] = dados[COLS_ZEROS_INVALIDOS].replace(0, np.nan)

        predicao = int(modelo.predict(dados)[0])
        probabilidades = modelo.predict_proba(dados)[0].tolist()

        return {
            "classe_prevista": predicao,
            "label": CLASSES[predicao],
            "probabilidades": {
                CLASSES[0]: round(probabilidades[0], 4),
                CLASSES[1]: round(probabilidades[1], 4),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao processar entrada: {str(e)}")
