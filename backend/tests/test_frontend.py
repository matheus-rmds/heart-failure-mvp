from html.parser import HTMLParser
from pathlib import Path
from predictor import FEATURE_NAMES
from schemas import FEATURES

INDEX_PATH = Path(__file__).parent.parent.parent / "frontend" / "index.html"

class FormFieldsParser(HTMLParser):
    #coleta os campos de input e select do formulario
    def __init__(self):
        super().__init__()
        self.fields = {}
        self._current_select = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in ("input", "select"):
            self.fields[attributes["name"]] = {"tag": tag, **attributes, "options": []}
        if tag == "select":
            self._current_select = attributes["name"]
        if tag == "option" and self._current_select:
            self.fields[self._current_select]["options"].append(attributes["value"])

    def handle_endtag(self, tag):
        if tag == "select":
            self._current_select = None

def parse_form_fields() -> dict:
    parser = FormFieldsParser()
    parser.feed(INDEX_PATH.read_text(encoding="utf-8"))
    return parser.fields

def test_form_has_exactly_the_model_features():
    #o formulario deve ter os 11 atributos do modelo e mais nada
    assert sorted(parse_form_fields()) == sorted(FEATURE_NAMES)

def test_numeric_inputs_use_the_valid_ranges_of_the_contract():
    #os limites minimo e maximo do formulario devem ser os do features.json
    fields = parse_form_fields()
    for name, feature in FEATURES.items():
        if feature["type"] == "binary":
            continue
        assert float(fields[name]["min"]) == feature["valid_min"], name
        assert float(fields[name]["max"]) == feature["valid_max"], name

def test_binary_fields_are_selects_with_the_contract_options():
    #campos binarios devem ser listas com os valores 0 e 1 do features.json
    fields = parse_form_fields()
    for name, feature in FEATURES.items():
        if feature["type"] != "binary":
            continue
        assert fields[name]["tag"] == "select", name
        assert set(fields[name]["options"]) - {""} == set(feature["options"]), name
