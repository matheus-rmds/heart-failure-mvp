import json
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

FEATURES_PATH = Path(__file__).parent / "features.json"

def load_features(path: Path = FEATURES_PATH) -> dict:
    """le a features.json e indexa os atributos pelo nome"""
    contract = json.loads(path.read_text(encoding="utf-8"))
    return {feature["name"]: feature for feature in contract["features"]}

FEATURES = load_features()

def valid_range(name: str) -> dict:
    """devolve os limites de validade de um atributo, no formato de Field()"""
    feature = FEATURES[name]
    return {"ge": feature["valid_min"], "le": feature["valid_max"]}

class PredictionRequest(BaseModel):
    """dados clinicos de um paciente: os 11 atributos de entrada do modelo"""
    model_config = ConfigDict(extra="forbid")

    age: float = Field(
        ..., description="Idade, em anos", **valid_range("age")
    )
    anaemia: Literal[0, 1] = Field(
        ..., description="Anemia (0 = não, 1 = sim)"
    )
    creatinine_phosphokinase: int = Field(
        ..., description="Nível da enzima CPK, em mcg/L",
        **valid_range("creatinine_phosphokinase"),
    )
    diabetes: Literal[0, 1] = Field(
        ..., description="Diabetes (0 = não, 1 = sim)"
    )
    ejection_fraction: int = Field(
        ..., description="Fração de ejeção, em %",
        **valid_range("ejection_fraction"),
    )
    high_blood_pressure: Literal[0, 1] = Field(
        ..., description="Hipertensão (0 = não, 1 = sim)"
    )
    platelets: float = Field(
        ..., description="Plaquetas no sangue", **valid_range("platelets")
    )
    serum_creatinine: float = Field(
        ..., description="Creatinina sérica, em mg/dL",
        **valid_range("serum_creatinine"),
    )
    serum_sodium: int = Field(
        ..., description="Sódio sérico, em mEq/L", **valid_range("serum_sodium")
    )
    sex: Literal[0, 1] = Field(
        ..., description="Sexo (0 = mulher, 1 = homem)"
    )
    smoking: Literal[0, 1] = Field(
        ..., description="Fumante (0 = não, 1 = sim)"
    )

class PredictionResponse(BaseModel):
    """resultado da previsao do modelo"""
    prediction: Literal[0, 1] = Field(
        ..., description="Classe prevista (0 = sobreviveu, 1 = óbito)"
    )
    label: str = Field(..., description="Nome da classe prevista")
    warnings: list[str] = Field(
        default_factory=list, description="Avisos sobre os dados informados"
    )
