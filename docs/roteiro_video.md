# Roteiro do vídeo — Tech Challenge Fase 4

**Duração alvo:** ~7 min (janela permitida: 4–10 min).
**Tom:** visão de negócio / clínica. Falar de *decisão médica*, não de código.
**Regra de ouro:** cada número que aparecer, traduzir em "e daí para o médico?".

---

## 0:00–0:45 · Abertura e problema

**Tela:** página *Início* do app.

**Falar:**
- "Fui contratado como cientista de dados de um hospital para ajudar a equipe
  médica a avaliar obesidade."
- A obesidade é multifatorial: genética, ambiente e comportamento.
- "Em vez de um modelo genérico, construí uma ferramenta com dois olhares —
  e vou mostrar por que essa distinção importa clinicamente."

---

## 0:45–2:00 · A base tem duas armadilhas (o diferencial)

**Tela:** *Dashboard*, seção 1 (fingerprint sintético + prova SMOTE).

**Falar:**
- "Antes de treinar qualquer coisa, dois fatos mudam tudo."
- **Armadilha 1 — o rótulo é o IMC disfarçado.** As faixas de peso batem com os
  cortes da OMS. Um modelo com peso e altura só recalcula a fórmula — não ajuda
  o médico, que já tem uma balança.
- **Armadilha 2 — 77% dos dados são sintéticos (SMOTE).** Mostrar o gráfico: o
  dado real é desbalanceado; o SMOTE o deixou uniforme. "~96% dos casos de
  obesidade grave são artificiais."
- Fechar: "Quem ignora isso apresenta 99% de acurácia como conquista. Eu prefiro
  ser honesto sobre o que o número significa."

---

## 2:00–2:45 · A estratégia: dois modelos

**Tela:** *Início*, os dois cartões (Track A / Track B).

**Falar:**
- **Track A — Diagnóstico:** usa peso e altura. Serve para *padronizar* a
  rotulagem. Assumidamente uma calculadora de IMC assistida.
- **Track B — Triagem:** sem peso nem altura. Estima risco só por hábitos — é o
  modelo que ajuda na *prevenção*, antes da balança.
- "O contraste entre os dois é a prova de que o mérito do Track A é a medição,
  não a inteligência."

---

## 2:45–4:30 · Demo do sistema preditivo (ao vivo)

**Tela:** *Diagnóstico* → preencher um paciente.

**Falar/fazer:**
- Preencher um caso (ex.: homem, 35, 1,75 m, 95 kg, sedentário, histórico
  familiar). Clicar **Avaliar**.
- Mostrar: classe prevista + IMC calculado + barra de probabilidades.
- "Aqui a leitura é confirmação: o paciente está em Obesidade I."

**Tela:** *Triagem de Risco* → mesmo paciente, **sem** peso/altura.

- Clicar **Avaliar risco**. Mostrar o medidor de risco.
- "Sem nenhuma medição, só pelos hábitos, o modelo já sinaliza risco alto. É
  isso que permite abrir a conversa preventiva numa triagem."

---

## 4:30–6:00 · Dashboard analítico (insights para a equipe)

**Tela:** *Dashboard*, seções 2 a 4.

**Falar:**
- **Ablação do IMC:** "Removendo a antropometria, a acurácia cai de 99% para
  80% — a prova visual de que o Track A é o IMC."
- **Fatores de risco (SHAP):** focar nos *acionáveis* — consumo de vegetais,
  atividade física, álcool, beliscar. "Idade e sexo pesam, mas não são alvo de
  intervenção; a conversa clínica foca no que dá para mudar."
- **Onde erra:** "Peso normal é a classe mais confundida — o meio-termo é
  ambíguo. Obesidade III é 'fácil', mas lembrando que é quase toda sintética."

---

## 6:00–6:45 · Resultados e honestidade

**Tela:** *Dashboard*, métricas do topo.

**Falar:**
- Track A: 98,8% · Track B: 78,7% — ambos acima da meta de 75%.
- Pipeline sem vazamento (pré-processamento fitado só no treino), XGBoost
  afinado com Optuna, validado em teste held-out.
- "O valor não está no número alto do Track A, e sim no Track B ser honesto
  sobre um problema difícil — e útil para prevenção."

---

## 6:45–7:15 · Fechamento

**Tela:** *Início*.

**Falar:**
- Recapitular: dois modelos, dois usos clínicos, com as ressalvas dos dados
  explícitas.
- "É uma ferramenta de apoio à decisão — não substitui o julgamento médico."
- Agradecer.

---

### Checklist antes de gravar
- [ ] App rodando e testado (`just app`).
- [ ] Caso de paciente escolhido e ensaiado (Diagnóstico + Triagem).
- [ ] Links preenchidos em `docs/entrega_links.txt`.
- [ ] Áudio limpo; tela em 1080p; zoom nos números.
- [ ] Cronometrar: manter entre 4 e 10 min.
