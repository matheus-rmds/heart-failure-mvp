import pandas as pd
from schemas import FEATURES, PredictionRequest, PredictionResponse

#a ordem do features.json é a mesma usada no treinamento do modelo
FEATURE_NAMES = list(FEATURES)
CLASS_LABELS = {0: "Sobreviveu", 1: "Óbito"}

def find_out_of_range_warnings(data: dict) -> list:
    #avisa quando um valor esta fora da faixa vista pelo modelo no treino
    warnings = []
    for name, feature in FEATURES.items():
        if "observed_min" not in feature:
            continue
        low, high = feature["observed_min"], feature["observed_max"]
        if not low <= data[name] <= high:
            warnings.append(
                f"{feature['label']} ({data[name]:g}) está fora da faixa observada "
                f"no treino ({low:g} a {high:g}); o resultado pode ser menos confiável."
            )
    return warnings

def predict(model, request: PredictionRequest) -> PredictionResponse:
    #aplica o modelo aos dados de um paciente e monta a resposta
    data = request.model_dump()
    row = pd.DataFrame([data], columns=FEATURE_NAMES)
    prediction = int(model.predict(row)[0])
    return PredictionResponse(
        prediction=prediction,
        label=CLASS_LABELS[prediction],
        warnings=find_out_of_range_warnings(data),
    )
