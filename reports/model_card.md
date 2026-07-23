# Model Card — Predição de Nível de Obesidade (POSTECH FIAP TC4)

## Visão geral

Dois modelos treinados sobre a base UCI #544 (*Estimation of Obesity Levels Based
On Eating Habits and Physical Condition*), servindo propósitos clínicos distintos:

| Track | Papel clínico | Features | Accuracy (teste) | F1-macro (teste) |
|---|---|---|---|---|
| **A** | Diagnóstico / confirmação de status | Todas (inclui peso, altura, IMC) | **98,8%** | 98,8% |
| **B** | Triagem de risco por estilo de vida | Comportamentais (sem antropometria) | **78,7%** | 78,0% |

Ambos superam a meta de 75%. Algoritmo: XGBoost afinado com Optuna, dentro de um
`Pipeline` com pré-processamento fitado apenas no treino (sem vazamento). Split
80/20 estratificado, `seed=42`.

## Uso pretendido

- **Track A** — apoio à *confirmação* de categoria de peso quando peso e altura já
  foram medidos. É, por construção, uma calculadora de IMC assistida: útil para
  padronizar a rotulagem, **não** para descoberta.
- **Track B** — *triagem* e conversa preventiva quando não há medição
  antropométrica (ou antes dela): estima risco de obesidade a partir de hábitos.

**Não é dispositivo médico.** Nenhuma decisão clínica deve ser tomada apenas com
base nestes modelos. São apoio à decisão de profissionais de saúde.

## Dados e procedência

Palechor, F. M. & de la Hoz Manotas, A. (2019). *Data in Brief*, 25, 104344.
DOI: 10.1016/j.dib.2019.104344. Indivíduos do México, Peru e Colômbia; 2111
registros, 17 atributos, 7 classes de peso.

**Ressalva central (dado sintético):** os autores documentam que **77% dos
registros foram gerados sinteticamente via SMOTE (Weka)** e apenas 23% são reais.
Verificamos na base: ~24% das linhas têm todas as escalas inteiras (candidatas a
reais) e o subset real é fortemente desbalanceado (Normal_Weight 55,7%,
Obesity_Type_III 0,6%), enquanto a base completa é artificialmente uniforme.
Consequência: **~96% das linhas de obesidade grave são sintéticas**, e o
balanceamento **não reflete prevalência populacional real**.

## Ablação do IMC (por que dois modelos)

O rótulo é essencialmente o IMC bucketizado nas faixas da OMS. Removendo
antropometria, a acurácia colapsa — prova de que o Track A "prevê" reconstruindo
a fórmula do rótulo:

| Cenário | Accuracy (CV) |
|---|---|
| Todas as features (+ IMC) | 99,0% |
| Sem IMC (mas com peso e altura) | 94,7% |
| Sem IMC, peso e altura (= comportamental) | 80,0% |

## Explicabilidade (Track B, SHAP)

Principais fatores de risco comportamental, por |SHAP| médio: **idade**, **sexo**,
**consumo de vegetais (FCVC)**, **histórico familiar** e **consumo de álcool
(CALC)**. Observação: idade e sexo liderarem pode refletir parcialmente a estrutura
do SMOTE (interpolação intra-classe), então a leitura clínica deve priorizar os
fatores acionáveis (FCVC, atividade física, álcool, petiscos).

## Limitações e riscos

- **Generalização.** Amostra de conveniência de três países latino-americanos,
  faixa etária estreita (14–61), majoritariamente sintética. Não validado em
  outras populações nem clinicamente.
- **Prevalência artificial.** Métricas por classe são otimistas para as classes
  graves, que são quase inteiramente sintéticas.
- **Track A não descobre nada.** Reproduz o IMC; seu alto desempenho não é sinal
  de mérito preditivo sobre comportamento.
- **Métrica.** `f1_macro` foi priorizada por tratar as classes igualmente, mas o
  balanceamento sintético reduz o valor informativo dessa escolha.

## Reprodutibilidade

`seed=42` em todo o pipeline. Versões e hiperparâmetros afinados registrados em
`models/metadata.json`. Reexecutar: `just data && just train && just evaluate`.
