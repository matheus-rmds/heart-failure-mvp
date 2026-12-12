import pickle
from pathlib import Path

MODEL_PATH = Path(__file__).parent / "model" / "model.pkl"

def load_model(path: Path = MODEL_PATH):
    #carrega o pipeline treinado (padronização + SVM) de um arquivo pickle
    with open(path, "rb") as file:
        return pickle.load(file)
