from pathlib import Path
from flask import send_from_directory
from flask_openapi3 import Info, OpenAPI, Tag
from model_loader import load_model
from predictor import predict
from schemas import PredictionRequest, PredictionResponse

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

info = Info(
    title="API de Previsão de Óbito em Insuficiência Cardíaca",
    version="1.0.0",
)
app = OpenAPI(
    __name__,
    info=info,
    static_folder=str(FRONTEND_DIR),
    static_url_path="/static",
)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  #recusa requisiçoes muito grandes

prediction_tag = Tag(name="Previsão", description="Previsão com o modelo de ML")

#o modelo é carregado uma unica vez, na inicializaçao da aplicaçao.
model = load_model()

@app.get("/", doc_ui=False)
def home():
    #pagina inicial: formulario de consulta ao modelo
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.post("/predict", tags=[prediction_tag], responses={200: PredictionResponse})
def post_predict(body: PredictionRequest):
    #preve se o resultado foi de sobreviveu ou de obito a partir dos dados clinicos
    return predict(model, body).model_dump()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
