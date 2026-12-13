"use strict";

const API_URL = "/predict";

const FIELD_LABELS = {
  age: "Idade",
  anaemia: "Anemia",
  creatinine_phosphokinase: "Nível de CPK",
  diabetes: "Diabetes",
  ejection_fraction: "Fração de ejeção",
  high_blood_pressure: "Hipertensão",
  platelets: "Plaquetas",
  serum_creatinine: "Creatinina sérica",
  serum_sodium: "Sódio sérico",
  sex: "Sexo",
  smoking: "Fumante",
};

//pacientes ficticios para facilitar a demonstraçao da aplicaçao
const EXAMPLES = {
  exampleA: {
    age: 65, anaemia: 0, creatinine_phosphokinase: 146, diabetes: 0,
    ejection_fraction: 20, high_blood_pressure: 0, platelets: 162000,
    serum_creatinine: 1.3, serum_sodium: 129, sex: 1, smoking: 1,
  },
  exampleB: {
    age: 55, anaemia: 0, creatinine_phosphokinase: 250, diabetes: 0,
    ejection_fraction: 60, high_blood_pressure: 0, platelets: 262000,
    serum_creatinine: 0.9, serum_sodium: 140, sex: 1, smoking: 0,
  },
};

const form = document.getElementById("prediction-form");
const submitButton = document.getElementById("submit-button");
const resultSection = document.getElementById("result");

//le os campos do formulario e devolve o corpo da requisiçao
function readFormValues() {
  const values = {};
  for (const name of Object.keys(FIELD_LABELS)) {
    values[name] = Number(form.elements[name].value);
  }
  return values;
}

//preenche o formulario com um paciente de exemplo
function fillForm(patient) {
  for (const [name, value] of Object.entries(patient)) {
    form.elements[name].value = String(value);
  }
  clearResult();
}

function clearResult() {
  resultSection.replaceChildren();
}

function setLoading(isLoading) {
  submitButton.disabled = isLoading;
  submitButton.textContent = isLoading ? "Consultando..." : "Consultar previsão";
}

//cria um elemento de texto
function createElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) {
    element.className = className;
  }
  if (text !== undefined) {
    element.textContent = text;
  }
  return element;
}

//mostra a previsao devolvida pela api
function showResult(data) {
  const outcomeClass = data.prediction === 1 ? "result--death" : "result--survived";
  const card = createElement("div", `result ${outcomeClass}`);
  card.append(
    createElement("p", "result__title", "Previsão do modelo"),
    createElement("p", "result__label", data.label),
  );

  if (data.warnings.length > 0) {
    const list = createElement("ul", "result__warnings");
    for (const warning of data.warnings) {
      list.append(createElement("li", "", warning));
    }
    card.append(list);
  }

  card.append(
    createElement(
      "p",
      "result__note",
      "Estimativa de um modelo com desempenho modesto, não substitui a avaliação médica.",
    ),
  );
  resultSection.replaceChildren(card);
}

//mostra uma mensagem de erro
function showError(message) {
  const card = createElement("div", "result result--error", "");
  card.setAttribute("role", "alert");
  card.append(createElement("p", "result__label", message));
  resultSection.replaceChildren(card);
}

//monta uma mensagem a partir da resposta de erro da api
function describeApiError(status, body) {
  if (status === 422 && Array.isArray(body)) {
    const labels = body.map((error) => FIELD_LABELS[error.loc[error.loc.length - 1]]);
    const uniqueLabels = [...new Set(labels.filter(Boolean))];
    if (uniqueLabels.length > 0) {
      return `Dados inválidos. Verifique: ${uniqueLabels.join(", ")}.`;
    }
  }
  return `A API recusou a requisição (código ${status}).`;
}

//envia os dados a api e devolve a resposta em json
async function requestPrediction(patient) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patient),
  });
  const body = await response.json().catch(() => null);
  return { ok: response.ok, status: response.status, body };
}

async function handleSubmit(event) {
  event.preventDefault();
  clearResult();
  setLoading(true);
  try {
    const { ok, status, body } = await requestPrediction(readFormValues());
    if (ok) {
      showResult(body);
    } else {
      showError(describeApiError(status, body));
    }
  } catch (error) {
    showError("Não foi possível conectar à API. Verifique se o servidor está em execução.");
  } finally {
    setLoading(false);
  }
}

form.addEventListener("submit", handleSubmit);
form.addEventListener("reset", clearResult);
for (const button of document.querySelectorAll("[data-example]")) {
  button.addEventListener("click", () => fillForm(EXAMPLES[button.dataset.example]));
}
