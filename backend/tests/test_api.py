import json
from pathlib import Path
import pandas as pd
import pytest
from app import app, model
from model_loader import MODEL_PATH
from predictor import FEATURE_NAMES

DATA_DIR = Path(__file__).parent / "data"
METADATA_PATH = MODEL_PATH.parent / "metadata.json"

@pytest.fixture()
def client():
    #cliente de teste do flask
    app.config.update(TESTING=True)
    return app.test_client()

@pytest.fixture()
def valid_payload():
    #dados de um paciente do conjunto de teste para api
    X_test = pd.read_csv(DATA_DIR / "X_test.csv")
    return json.loads(X_test.iloc[[0]].to_json(orient="records"))[0]

def test_feature_order_matches_training_metadata():
    #api monta a entrada na mesma ordem usada no treino
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    assert FEATURE_NAMES == metadata["feature_names"]

def test_predict_returns_the_model_prediction(client, valid_payload):
    #a resposta da api deve ser parecida com a previsao do modelo
    response = client.post("/predict", json=valid_payload)
    expected = int(model.predict(pd.DataFrame([valid_payload]))[0])
    assert response.status_code == 200
    assert response.json["prediction"] == expected
    assert response.json["label"] in {"Sobreviveu", "Óbito"}
    assert response.json["warnings"] == []

def test_predict_rejects_age_above_the_limit(client, valid_payload):
    #idade acima do limite maximo deve ser recusada
    response = client.post("/predict", json={**valid_payload, "age": 121})
    assert response.status_code == 422

def test_predict_accepts_the_maximum_valid_age(client, valid_payload):
    #idade maxima permitida deve ser aceita
    response = client.post("/predict", json={**valid_payload, "age": 120})
    assert response.status_code == 200

def test_predict_rejects_missing_field(client, valid_payload):
    #todos os atributos sao obrigatorios
    del valid_payload["serum_sodium"]
    response = client.post("/predict", json=valid_payload)
    assert response.status_code == 422

def test_predict_rejects_unknown_field(client, valid_payload):
    #coluna time foi excluida do modelo e nao deve ser aceita
    response = client.post("/predict", json={**valid_payload, "time": 100})
    assert response.status_code == 422

def test_predict_warns_when_value_is_outside_training_range(client, valid_payload):
    #idade plausivel, mas abaixo do minimo visto no treino, gera um aviso
    response = client.post("/predict", json={**valid_payload, "age": 39})
    assert response.status_code == 200
    assert any("Idade" in warning for warning in response.json["warnings"])

def test_home_serves_the_frontend(client):
    #pagina inicial deve entregar o formulario
    with client.get("/") as response:
        assert response.status_code == 200
        assert "text/html" in response.content_type

@pytest.mark.parametrize("asset", ["style.css", "script.js"])
def test_frontend_assets_are_served(client, asset):
    #arquivos de estilo e de script do frontend devem estar acessiveis
    with client.get(f"/static/{asset}") as response:
        assert response.status_code == 200
