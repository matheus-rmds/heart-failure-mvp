"""
caso o arquivo model.pkl, localizado em model, for 
substituido por um modelo que nao atinja os requisitos
minimos abaixo, o teste falha e esse modelo nao deve ser implantado
"""

import json
from pathlib import Path
import pandas as pd
import pytest
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from model_loader import MODEL_PATH, load_model

DATA_DIR = Path(__file__).parent / "data"
METADATA_PATH = MODEL_PATH.parent / "metadata.json"
TARGET_COLUMN = "DEATH_EVENT"

#requisitos minimos de desempenho para a classe de obito
MIN_RECALL = 0.50       #o modelo deve identificar pelo menos metade dos obitos
MIN_PRECISION = 0.40    #acima da frequencia de obitos (cerca de 0,32)
MIN_F1 = 0.45           #equilibrio entre precisao e recall

@pytest.fixture(scope="module")
def model():
    #modelo que sera implantado
    return load_model()

@pytest.fixture(scope="module")
def holdout_data():
    #conjunto de testes que o modelo nunca viu durante o treino
    X_test = pd.read_csv(DATA_DIR / "X_test.csv")
    y_test = pd.read_csv(DATA_DIR / "y_test.csv")[TARGET_COLUMN]
    return X_test, y_test

def compute_metrics(y_true, y_pred) -> dict:
    #calcula as metricas de desempenho da classe obito
    return {
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }

def find_violations(metrics: dict) -> list:
    #devolve a lista de requisitos de desempenho que nao foram atendidos
    requirements = {
        "recall": MIN_RECALL,
        "precision": MIN_PRECISION,
        "f1": MIN_F1,
    }
    return [
        f"{name} = {metrics[name]:.3f} (mínimo exigido: {minimum:.2f})"
        for name, minimum in requirements.items()
        if metrics[name] < minimum
    ]

def test_installed_sklearn_matches_model_metadata():
    #o modelo so é confiavel com a mesma versao do scikit-learn do treino
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    assert sklearn.__version__ == metadata["sklearn_version"]

def test_model_predicts_binary_labels_for_every_case(model, holdout_data):
    #o modelo deve devolver 0 ou 1 para cada paciente
    X_test, y_test = holdout_data
    predictions = model.predict(X_test)
    assert len(predictions) == len(y_test)
    assert set(predictions) <= {0, 1}

def test_model_meets_performance_requirements(model, holdout_data):
    #portão de qualidade: o modelo deve atender aos requisitos minimos
    X_test, y_test = holdout_data
    metrics = compute_metrics(y_test, model.predict(X_test))
    violations = find_violations(metrics)
    assert not violations, "Modelo reprovado: " + "; ".join(violations)

@pytest.mark.parametrize(
    "trivial_model",
    [
        DummyClassifier(strategy="most_frequent"),
        DummyClassifier(strategy="constant", constant=1),
    ],
    ids=["always_survives", "always_dies"],
)

def test_requirements_reject_trivial_models(trivial_model, holdout_data):
    #verifica o proprio portao: modelos triviais precisam ser reprovados
    X_test, y_test = holdout_data
    trivial_model.fit(X_test, y_test)
    metrics = compute_metrics(y_test, trivial_model.predict(X_test))
    assert find_violations(metrics)
