"""Definição dos campos do formulário e rótulos amigáveis (fonte única).

Mantém o mapeamento label PT-BR -> valor cru do modelo num só lugar, usado
pelas duas páginas de predição.
"""

from __future__ import annotations

# Ordem clínica das classes + rótulos em português
CLASS_ORDER = [
    "Insufficient_Weight",
    "Normal_Weight",
    "Overweight_Level_I",
    "Overweight_Level_II",
    "Obesity_Type_I",
    "Obesity_Type_II",
    "Obesity_Type_III",
]
CLASS_PT = {
    "Insufficient_Weight": "Abaixo do peso",
    "Normal_Weight": "Peso normal",
    "Overweight_Level_I": "Sobrepeso I",
    "Overweight_Level_II": "Sobrepeso II",
    "Obesity_Type_I": "Obesidade I",
    "Obesity_Type_II": "Obesidade II",
    "Obesity_Type_III": "Obesidade III",
}
# classes que caracterizam risco (acima do peso normal) — usado na triagem
RISK_CLASSES = {
    "Overweight_Level_I",
    "Overweight_Level_II",
    "Obesity_Type_I",
    "Obesity_Type_II",
    "Obesity_Type_III",
}

CATEGORICAL = ["Gender", "family_history", "FAVC", "SMOKE", "SCC", "MTRANS", "CAEC", "CALC"]

# type: select | number | scale
FIELDS: dict[str, dict] = {
    "Gender": {
        "label": "Sexo biológico",
        "type": "select",
        "options": {"Feminino": "Female", "Masculino": "Male"},
    },
    "Age": {
        "label": "Idade (anos)",
        "type": "number",
        "min": 14,
        "max": 61,
        "default": 30,
        "step": 1,
    },
    "Height": {
        "label": "Altura (m)",
        "type": "number",
        "min": 1.45,
        "max": 1.98,
        "default": 1.70,
        "step": 0.01,
        "track": "A",
    },
    "Weight": {
        "label": "Peso (kg)",
        "type": "number",
        "min": 39.0,
        "max": 173.0,
        "default": 70.0,
        "step": 0.5,
        "track": "A",
    },
    "family_history": {
        "label": "Histórico familiar de sobrepeso",
        "type": "select",
        "options": {"Sim": "yes", "Não": "no"},
    },
    "FAVC": {
        "label": "Consome alimentos muito calóricos com frequência?",
        "type": "select",
        "options": {"Sim": "yes", "Não": "no"},
    },
    "FCVC": {
        "label": "Frequência de vegetais nas refeições",
        "type": "scale",
        "min": 1,
        "max": 3,
        "labels": {1: "Raramente", 2: "Às vezes", 3: "Sempre"},
    },
    "NCP": {
        "label": "Refeições principais por dia",
        "type": "scale",
        "min": 1,
        "max": 4,
        "labels": {1: "1", 2: "2", 3: "3", 4: "4+"},
    },
    "CAEC": {
        "label": "Belisca entre as refeições?",
        "type": "select",
        "options": {
            "Não": "no",
            "Às vezes": "Sometimes",
            "Frequentemente": "Frequently",
            "Sempre": "Always",
        },
    },
    "SMOKE": {"label": "Fuma?", "type": "select", "options": {"Sim": "yes", "Não": "no"}},
    "CH2O": {
        "label": "Consumo de água por dia",
        "type": "scale",
        "min": 1,
        "max": 3,
        "labels": {1: "< 1 L", 2: "1–2 L", 3: "> 2 L"},
    },
    "SCC": {
        "label": "Monitora as calorias ingeridas?",
        "type": "select",
        "options": {"Sim": "yes", "Não": "no"},
    },
    "FAF": {
        "label": "Atividade física semanal",
        "type": "scale",
        "min": 0,
        "max": 3,
        "labels": {0: "Nenhuma", 1: "1–2×", 2: "3–4×", 3: "5×+"},
    },
    "TUE": {
        "label": "Tempo diário em telas",
        "type": "scale",
        "min": 0,
        "max": 2,
        "labels": {0: "0–2 h", 1: "3–5 h", 2: "> 5 h"},
    },
    "CALC": {
        "label": "Consumo de álcool",
        "type": "select",
        "options": {
            "Não": "no",
            "Às vezes": "Sometimes",
            "Frequentemente": "Frequently",
            "Sempre": "Always",
        },
    },
    "MTRANS": {
        "label": "Transporte habitual",
        "type": "select",
        "options": {
            "Automóvel": "Automobile",
            "Moto": "Motorbike",
            "Bicicleta": "Bike",
            "Transporte público": "Public_Transportation",
            "A pé": "Walking",
        },
    },
}
