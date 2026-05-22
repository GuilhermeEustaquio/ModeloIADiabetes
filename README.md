# CP6 — API de Predição de Diabetes

Backend em FastAPI que serve um modelo de classificação binária treinado no dataset **Pima Indians Diabetes** (CP5). O modelo prevê a presença ou ausência de diabetes a partir de 8 features clínicas.

## Pré-requisitos

- Python 3.10+

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn main:app --reload
```

O servidor sobe em `http://127.0.0.1:8000`.  
Documentação interativa disponível em `http://127.0.0.1:8000/docs`.

---

## Endpoints

### `GET /`

Retorna metadados do modelo: nome, classes possíveis e features esperadas.

```bash
curl http://127.0.0.1:8000/
```

Resposta:

```json
{
  "modelo": "Classificador de Diabetes (Pima Indians Dataset)",
  "algoritmo": "Pipeline scikit-learn (SimpleImputer + StandardScaler + Classificador)",
  "classes": {"0": "Sem Diabetes", "1": "Com Diabetes"},
  "features_esperadas": ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
}
```

---

### `POST /predict`

Recebe as features do paciente e retorna a classe prevista e as probabilidades.

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Pregnancies": 2,
    "Glucose": 138,
    "BloodPressure": 62,
    "SkinThickness": 35,
    "Insulin": 0,
    "BMI": 33.6,
    "DiabetesPedigreeFunction": 0.127,
    "Age": 47
  }'
```

Resposta:

```json
{
  "classe_prevista": 1,
  "label": "Com Diabetes",
  "probabilidades": {
    "Sem Diabetes": 0.32,
    "Com Diabetes": 0.68
  }
}
```

**Campos obrigatórios:**

| Campo | Tipo | Descrição |
|---|---|---|
| Pregnancies | int | Número de gestações |
| Glucose | float | Concentração de glicose (mg/dL) |
| BloodPressure | float | Pressão arterial diastólica (mm Hg) |
| SkinThickness | float | Espessura da dobra cutânea tricipital (mm) |
| Insulin | float | Insulina sérica 2h (mu U/ml) |
| BMI | float | Índice de Massa Corporal (kg/m²) |
| DiabetesPedigreeFunction | float | Função de pedigree de diabetes |
| Age | int | Idade (anos) |

---

## Tratamento de erros

Se a entrada estiver malformada ou faltar algum campo, a API retorna status `422` com detalhes dos campos inválidos (validação Pydantic). Erros inesperados no processamento retornam status `400` com mensagem descritiva.
