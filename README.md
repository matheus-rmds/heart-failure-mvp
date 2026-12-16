# Previsão de Óbito em Pacientes com Insuficiência Cardíaca

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/matheus-rmds/heart-failure-mvp/blob/main/notebook/Heart_Failure_MVP.ipynb)

MVP de classificação binária em machine learning integrado a uma aplicação full stack. O modelo foi treinado com scikit-learn, implementando uma API Flask e consumido por uma interface web para predição de óbito clínico.

> Aviso: Projeto estritamente acadêmico. O modelo possui desempenho modesto e não deve ser utilizado para decisões clínicas.

## Estrutura do repositório

```text
heart-failure-mvp/
├── README.md
├── data/
│   └── heart_failure_clinical_records_dataset.csv
├── notebook/
│   └── Heart_Failure_MVP.ipynb
├── backend/
│   ├── app.py
│   ├── schemas.py
│   ├── predictor.py
│   ├── model_loader.py
│   ├── features.json
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── model/
│   │   ├── model.pkl
│   │   └── metadata.json
│   └── tests/
│       ├── test_model.py
│       ├── test_api.py
│       ├── test_frontend.py
│       └── data/
└── frontend/
    ├── index.html
    ├── script.js
    └── style.css
```

## Dataset e Notebook

- Dataset: Heart Failure Clinical Records [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5Z89R.
- Composição: 299 registros clínicos (Faisalabad, Paquistão, 2015) com 12 atributos e a variável-alvo `DEATH_EVENT` (0 = sobreviveu, 1 = óbito). Licença CC BY 4.0.
- Pré-processamento: A coluna `time` (tempo de acompanhamento) foi removida por caracterizar vazamento de dados, restando 11 atributos preditores.
- Notebook: O arquivo `notebook/Heart_Failure_MVP.ipynb` executa de forma independente no Google Colab carregando o CSV diretamente via URL deste repositório. Contém a análise exploratória, pipelines com padronização, comparação de algoritmos (KNN, Árvore de Classificação, Naive Bayes e SVM), otimização de hiperparâmetros e exportação do modelo.

## Resultados do modelo

O modelo selecionado via validação cruzada foi o SVM Linear (`C=10`, `class_weight='balanced'`) com `StandardScaler`.

| Métrica (classe óbito) | Validação cruzada | Teste (60 pacientes) |
|---|---|---|
| Recall | 0,762 | 0,526 |
| Precisão | 0,622 | 0,476 |
| F1-Score | 0,681 | 0,500 |
| Acurácia | 0,770 | 0,667 |

No conjunto de teste (19 óbitos), o modelo identificou 10 óbitos e gerou 11 falsos positivos. Como os dados são desbalanceados, a avaliação prioriza Recall e F1-Score em vez da acurácia.

## Como executar a aplicação

Pré-requisitos: Python 3.9 a 3.13 e Git. Os comandos abaixo são para Windows.

```bash
# 1. Clonar o repositório e acessar o backend
git clone https://github.com/matheus-rmds/heart-failure-mvp.git
cd heart-failure-mvp/backend

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate

# 3. Instalar dependências (scikit-learn fixado em 1.6.1 para compatibilidade com o .pkl)
python -m pip install -r requirements.txt

# 4. Executar os testes automatizados (18 testes esperados)
python -m pytest -v

# 5. Iniciar o servidor
python app.py
```

Acesse a URL exibida no terminal pelo navegador. A interface já conta com botões para preencher dois casos de exemplo e exibe a documentação interativa da API (Swagger/ReDoc) no rodapé.

## Testes automatizados (PyTest)

A suíte em `backend/tests/` valida o modelo, a API e o alinhamento com o front-end. O arquivo `test_model.py` atua como barreira de qualidade antes de qualquer implantação, verificando a versão do scikit-learn, o formato das saídas e os limites mínimos no conjunto de teste:

| Métrica | Threshold mínimo | Objetivo |
|---|---|---|
| Recall | 0,50 | Garantir a identificação de pelo menos metade dos óbitos |
| Precisão | 0,40 | Superar a prevalência da classe (~0,32) e evitar alertas indiscriminados |
| F1-Score | 0,45 | Manter equilíbrio mínimo entre precisão e recall |

## Boas Práticas de Desenvolvimento de Software Seguro

Como este projeto lida com dados clínicos — considerados **dados pessoais sensíveis** pela LGPD —, a aplicação de boas práticas da disciplina de Desenvolvimento de Software Seguro ajuda a proteger a privacidade dos pacientes e a integridade do sistema em um cenário real:

* Anonimização e Privacy by Design: Embora o dataset público não contenha nomes ou CPFs, a combinação de variáveis clínicas e demográficas (como idade, sexo e hábitos) pode permitir a reidentificação indireta de pacientes em amostras pequenas. Em produção, recomenda-se aplicar técnicas de anonimização ou generalização (como faixas etárias) antes do treinamento do modelo.
* Minimização e Não Persistência de Dados: A API foi projetada para receber apenas os 12 atributos necessários para a predição em memória, sem salvar os dados enviados pelos usuários em banco de dados ou logs, reduzindo o risco de vazamento.
* Comunicação Segura e Controle de Acesso: Em um ambiente hospitalar, a comunicação entre o frontend e o backend deve utilizar HTTPS com TLS para evitar interceptação de dados em trânsito, além de exigir autenticação para restringir o uso da ferramenta a profissionais autorizados.
* Integridade do Modelo e Validação de Entrada: Como arquivos serializados (`.pkl`) podem ser adulterados, recomenda-se verificar o hash SHA-256 do modelo antes de carregá-lo no back-end. Além disso, a validação dos campos de entrada (`schemas.py`) evita falhas causadas por dados malformados ou fora do domínio esperado.

## API

Backeend desenvolvido em Flask, Flask-OpenAPI3 e Pydantic, carregando o modelo uma única vez na inicialização. Os limites de cada atributo são centralizados em `backend/features.json`.

Exemplo de requisição:
```json
{
  "age": 65, "anaemia": 0, "creatinine_phosphokinase": 146, "diabetes": 0,
  "ejection_fraction": 20, "high_blood_pressure": 0, "platelets": 162000,
  "serum_creatinine": 1.3, "serum_sodium": 129, "sex": 1, "smoking": 1
}
```

Exemplo de resposta:
```json
{
  "label": "Óbito",
  "prediction": 1,
  "warnings": []
}
```

- `warnings`: alerta quando um valor é clinicamente plausível, mas está fora da faixa observada no treino.
- Entradas com campos ausentes, desconhecidos ou fora dos limites retornam HTTP 422.

## Segurança e privacidade de dados

- Anonimização: O dataset utilizado já é anonimizado na origem (sem nomes, documentos ou identificadores diretos). Em um cenário real com prontuários médicos (dados sensíveis pela LGPD), seria necessário remover identificadores diretos, aplicar pseudonimização e generalizar atributos como idade em faixas para reduzir risco de reidentificação.
- Validação e defesa na API: Todas as entradas passam por validação estrita de schema e faixa de valores via Pydantic antes de chegarem ao modelo, mitigando injeção de dados malformados.
- Trânsito e armazenamento: Em produção, a API deve operar exclusivamente sobre HTTPS, sem registrar dados clínicos sensíveis em logs de aplicação.

## Limitações

- Amostra reduzida (299 pacientes no total; 60 no teste) e restrita a um único hospital no Paquistão (2015), impedindo generalização clínica.
- Exclusão da variável `time` reduz o poder preditivo, mas é necessária para evitar vazamento de informação.

## Vídeo de apresentação

Link do vídeo:

## Créditos

- Dataset: Heart Failure Clinical Records [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5Z89R. (Licença CC BY 4.0)
