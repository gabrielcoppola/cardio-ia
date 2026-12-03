# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Admnistração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# CardioIA

## Grupo 69

## 👨‍🎓 Integrantes:
- <a href="https://github.com/gabrielcoppola">Gabriel Coppola</a>

## 👩‍🏫 Professores:
### Tutor(a)
- <a href="https://github.com/Leoruiz197">Leonardo Ruiz</a>


## 📜 Descrição

O **CardioIA** é uma plataforma acadêmica que simula o ecossistema de uma cardiologia
moderna. O projeto evolui ao longo das fases do curso, e cada fase fica na sua própria
pasta dentro de `src/`, `document/` e `assets/`.

| Fase | Tema | Onde está |
|------|------|-----------|
| **4** | [Assistente Cardiológico Virtual: visão computacional em radiografias](#fase-4--assistente-cardiológico-virtual-visão-computacional) | `src/fase4/` |
| 3 | [Monitoramento contínuo com IoT: Edge, Fog e Cloud](#fase-3--monitoramento-contínuo-iot-edge-fog-e-cloud) | `src/fase3/` |
| 2 | [Diagnóstico automatizado: IA no estetoscópio digital](#fase-2--diagnóstico-automatizado-ia-no-estetoscópio-digital) | `src/fase2/` |

## 📄 Relatórios

Os relatórios ficam na pasta [`document/`](document/), separados por fase:

| Fase | Relatório | Arquivo |
|------|-----------|---------|
| **4** | **Parte 1 — Pré-processamento de imagens:** etapas do pipeline e justificativa de cada escolha | [`document/fase4/relatorio_parte1_preprocessamento.md`](document/fase4/relatorio_parte1_preprocessamento.md) ([PDF](document/fase4/relatorio_parte1_preprocessamento.pdf)) |
| **4** | **Parte 1 — Notebook renderizado** com todas as saídas (abre no navegador, sem Jupyter) | [`document/fase4/01_preprocessamento_imagens.html`](document/fase4/01_preprocessamento_imagens.html) |
| **4** | **Parte 2 — Notebook renderizado:** treino, métricas, Grad-CAM e protótipo no notebook | [`document/fase4/02_classificacao_cnn.html`](document/fase4/02_classificacao_cnn.html) |
| **4** | **Parte 2 — Prints das métricas:** matrizes de confusão, ROC, curvas de treino, Grad-CAM e tabela de resultados | [`assets/fase4/`](assets/fase4/) |
| 3 | Parte 1 — Edge Computing: fluxo de funcionamento, armazenamento em SPIFFS e lógica de resiliência offline | [`document/fase3/relatorio_parte1_edge.md`](document/fase3/relatorio_parte1_edge.md) |
| 3 | Parte 2 — Fog/Cloud: MQTT, configuração do broker, dashboard Node-RED, segurança e evidências (prints) | [`document/fase3/relatorio_parte2_mqtt_dashboard.md`](document/fase3/relatorio_parte2_mqtt_dashboard.md) |
| 2 | Notebook do classificador renderizado (abre no navegador, sem Jupyter) | [`document/fase2/classificador_risco.html`](document/fase2/classificador_risco.html) |
| 2 | Saída completa da extração de sintomas (Parte 1) | [`document/fase2/other/relatorio_parte1.txt`](document/fase2/other/relatorio_parte1.txt) |

Os prints usados como evidência ficam em [`assets/`](assets/), também separados por fase.


---

## Fase 4 — Assistente Cardiológico Virtual (Visão Computacional)

🔗 **Notebooks no Colab:**
[Parte 1 — pré-processamento](https://colab.research.google.com/github/gabrielcoppola/cardio-ia/blob/main/src/fase4/parte1_preprocessamento/01_preprocessamento_imagens.ipynb) ·
[Parte 2 — CNN e Transfer Learning](https://colab.research.google.com/github/gabrielcoppola/cardio-ia/blob/main/src/fase4/parte2_classificacao/02_classificacao_cnn.ipynb)

A Fase 4 leva o CardioIA para as **imagens médicas**. O protótipo recebe uma radiografia de
tórax e responde a uma pergunta cardiológica concreta: **há sinais de cardiomegalia (coração
aumentado)?** A base é o **NIH ChestX-ray14** (112.120 radiografias, 14 achados), o dataset
público indicado no enunciado. Dos 14 achados, cardiomegalia é o único diretamente cardíaco,
e por isso a tarefa ficou binária: **Cardiomegalia × Normal**.

**Parte 1 — Pré-processamento.** O pipeline converte qualquer entrada (PNG de 8 ou 16 bits,
RGBA, NPZ) para cinza 8 bits. Depois, **quadra a imagem com bordas pretas antes de
redimensionar** para 224×224: esticar a imagem mudaria a proporção coração/tórax, que é
exatamente o critério clínico da cardiomegalia (índice cardiotorácico). Em seguida aplica
**CLAHE** para realçar a silhueta cardíaca, balanceia as classes 1:1 (há ~20 normais para cada
cardiomegalia) e separa treino, validação e teste **sem vazamento**: pacientes não se repetem
entre conjuntos, e o hash de cada imagem confirma que nenhuma foi duplicada. A normalização
fica **dentro dos modelos**, como camada, para que o protótipo aplique exatamente a mesma
transformação do treino.

**Parte 2 — Classificação com CNN.** Duas abordagens, avaliadas no mesmo conjunto de teste:

| Abordagem | Arquitetura | Treino |
|---|---|---|
| **CNN do zero** | 4 blocos (2× Conv 3×3 + BatchNorm + ReLU, MaxPool), 32→256 filtros, Global Average Pooling, ~1,2 M parâmetros | Adam 1e-3, EarlyStopping por AUC de validação |
| **Transfer Learning** | ResNet50 pré-treinada no ImageNet (VGG16 opcional), cinza replicado em 3 canais + normalização do ImageNet | estágio 1: só o topo (1e-3); estágio 2: *fine-tuning* do bloco `conv5` (1e-5) |

O aumento de dados usa rotação, translação, zoom e contraste, mas **não usa espelhamento
horizontal**: o coração fica à esquerda, e uma radiografia espelhada simularia dextrocardia.
O limiar de decisão é escolhido **na validação** (índice de Youden) e só então aplicado ao teste.

**Interpretabilidade.** Cada previsão vem acompanhada de um **Grad-CAM**, que mostra onde o
modelo olhou. É a continuação direta do achado da Fase 2 ("o modelo acerta pelo motivo
errado"): calor sobre a silhueta cardíaca é o esperado, e calor em bordas, letras ou marcadores
do aparelho denuncia um atalho.

**Protótipo.** Uma interface web em **Flask** recebe a radiografia (ou um exemplo do conjunto de
teste com um clique) e mostra a decisão dos dois modelos, a probabilidade com o limiar marcado na
barra, a firmeza da decisão, o Grad-CAM e um aviso quando os modelos discordam. A rota
`/api/analisar` devolve o mesmo resultado em JSON, pronto para um app mobile. O notebook 02
também tem uma versão do protótipo dentro do próprio Colab. Veja o protótipo em funcionamento no
fim da seção [Resultados](#-resultados).

### 📄 Relatórios e evidências da Fase 4

- **Parte 1 — Pré-processamento:** [`document/fase4/relatorio_parte1_preprocessamento.md`](document/fase4/relatorio_parte1_preprocessamento.md)
  (também em [PDF](document/fase4/relatorio_parte1_preprocessamento.pdf)). Descreve as etapas e
  justifica cada escolha.
- **Notebooks renderizados** (com todas as saídas da execução no Colab, abrem sem Jupyter):
  [`01_preprocessamento_imagens.html`](document/fase4/01_preprocessamento_imagens.html) e
  [`02_classificacao_cnn.html`](document/fase4/02_classificacao_cnn.html), em `document/fase4/`.
- **Prints das métricas:** em [`assets/fase4/`](assets/fase4/), gerados pelo notebook 02: matrizes
  de confusão, métricas lado a lado com curva ROC, curvas de treino, Grad-CAM e tabela de métricas
  (`02_tabela_metricas.md`).

### 🔧 Como executar a Fase 4

**1. Notebooks (Google Colab, recomendado)**

1. Abra o notebook da Parte 1 pelo link acima, escolha `Ambiente de execução → Alterar tipo → T4 GPU`
   e rode **Executar tudo**. Autorize o acesso ao Google Drive: os resultados ficam em
   `MyDrive/CardioIA_Fase4/`. O download do dataset (MedMNIST+, ~4 GB) leva alguns minutos.
2. Abra o notebook da Parte 2 e rode **Executar tudo** (~15–25 min com GPU).
3. Copie do Drive para o repositório:

   | De `MyDrive/CardioIA_Fase4/` | Para |
   |---|---|
   | `figuras/*` | `assets/fase4/` |
   | `modelos/*` (`metadata.json` + `.keras`) | `src/fase4/prototipo/modelos/` |
   | `exemplos/*` | `src/fase4/prototipo/static/exemplos/` |

> Para usar os PNGs originais do Kaggle (1024 px) em vez do MedMNIST+, mude `FONTE = "kaggle"`
> na configuração do notebook 01. Com `FONTE = "local"`, ele lê qualquer pasta no formato do NIH.
> Fora do Colab, dentro do repositório, os notebooks gravam os dados em `dados/fase4/` (fora do
> git), as figuras em `assets/fase4/` e os modelos direto na pasta do protótipo.

**2. Protótipo web (local)**

```bash
pip install -r config/requirements.txt
python src/fase4/prototipo/app.py
```

Abra `http://127.0.0.1:5000`, envie uma radiografia ou clique em um dos exemplos.

```bash
# API JSON (para integração com app mobile)
curl -F "imagem=@minha_radiografia.png" http://127.0.0.1:5000/api/analisar
```

**3. Tudo de uma vez (local, com nbconvert)**

```bash
bash scripts/fase4_executar_tudo.sh
```

### 📊 Resultados

Os números abaixo vêm do **conjunto de teste**: 1.164 radiografias (582 com cardiomegalia e 582
normais) que não foram usadas no treino (3.900) nem na escolha do limiar, feita na validação (480).
Fonte: [`assets/fase4/02_tabela_metricas.md`](assets/fase4/02_tabela_metricas.md).

| Modelo | Limiar | Acurácia | Precisão | Recall (sensib.) | Especificidade | F1-score | AUC-ROC |
|---|---|---|---|---|---|---|---|
| **CNN do zero** (recomendado) | 0,388 | **78,6%** | 74,0% | **88,3%** | 68,9% | **0,805** | **0,865** |
| Transfer Learning (ResNet50) | 0,480 | 77,3% | **75,9%** | 80,1% | **74,6%** | 0,779 | 0,856 |

| Matriz de confusão (teste) | Cardiomegalias detectadas | Cardiomegalias perdidas | Normais corretos | Alarmes falsos |
|---|---|---|---|---|
| CNN do zero | 514 | **68** | 401 | 181 |
| Transfer Learning (ResNet50) | 466 | 116 | 434 | **148** |

<p align="center">
<img src="assets/fase4/02_matrizes_confusao.png" alt="Matrizes de confusão" width=70%>
</p>
<p align="center">
<img src="assets/fase4/02_comparacao_metricas_roc.png" alt="Métricas e curva ROC" width=90%>
</p>

#### O que os números mostram

**1. Os dois modelos empatam na capacidade de separar as classes.** A AUC é 0,865 contra 0,856. A
diferença (0,009) é menor que o erro-padrão da AUC para 582 + 582 imagens (cerca de 0,01). Nenhum dos
dois é "o melhor" com segurança.

**2. A vantagem da CNN em recall vem do limiar, não da arquitetura.** O limiar escolhido na
validação para a CNN (0,388) ficou mais baixo. No limiar de 0,5, a CNN detecta 466 cardiomegalias
e perde 116, **os mesmos números** do ResNet50. O ganho de 48 casos detectados custa 33 alarmes
falsos a mais. Foi uma troca de política de triagem, não um modelo que "enxerga melhor".

**3. O Transfer Learning não rendeu o esperado, e as curvas mostram o motivo.** No *fine-tuning*, a
AUC de treino do ResNet50 sobe até 0,96 enquanto a de validação estaciona em 0,85, e a perda de
validação volta a subir no fim: o modelo começou a decorar o treino. As características do ImageNet
(fotos coloridas de objetos) estão longe de radiografias em tons de cinza, e 3.900 imagens bastam
para uma CNN pequena aprender do zero. A CNN simples teve uma distância bem menor entre treino e
validação (~0,90 × 0,86).

<p align="center">
<img src="assets/fase4/02_curvas_cnn_simples.png" alt="Curvas de treino da CNN do zero" width=90%>
<img src="assets/fase4/02_curvas_transfer_resnet50.png" alt="Curvas de treino do ResNet50" width=90%>
</p>

**4. O achado: quem vence nos números olha para o lugar errado com mais frequência.** No Grad-CAM, o
ResNet50 concentra o calor sobre a **silhueta cardíaca** nos quatro exemplos. A CNN do zero só faz
isso no normal correto (segunda linha). Nos outros casos, o calor vai para o hilo e o mediastino
superior e, no alarme falso (última linha), para os **campos pulmonares**: a CNN decide
"cardiomegalia" olhando para o pulmão. É o mesmo padrão da Fase 2: **acertar não
prova que o modelo entendeu a questão**. A amostra tem só quatro imagens, então isso é um indício e
não uma conclusão. A próxima etapa seria medir, em todo o teste, a fração do calor que cai dentro da
área cardíaca.

<p align="center">
<img src="assets/fase4/02_gradcam_exemplos.png" alt="Grad-CAM: CNN do zero × ResNet50" width=60%>
</p>

**5. Os modelos são sensíveis ao contraste da entrada.** Durante a integração do protótipo, os
exemplos (que já estavam pré-processados) receberam o CLAHE uma segunda vez. Para a mesma radiografia
normal, a CNN foi de 0,86 para 0,24 de probabilidade, e uma cardiomegalia caiu de 0,45 para 0,12. O
erro foi corrigido, mas mostra que a **padronização da entrada** é requisito clínico: uma radiografia
de outro aparelho, com outro contraste, pode mudar a resposta. Por isso o pré-processamento fica em
um único arquivo, usado pelo treino e pelo protótipo.

**Escolha para o protótipo.** O notebook marca a CNN do zero como recomendada (maior AUC e recall),
mas o protótipo **mostra sempre os dois modelos** e avisa quando eles discordam. Com desempenho
empatado e atenção em lugares diferentes, a discordância é exatamente o caso que deve ir para um
especialista.

#### O limiar de decisão (CNN do zero)

| Limiar | Acurácia | Sensibilidade | Especificidade | Cardiomegalias perdidas | Alarmes falsos |
|---|---|---|---|---|---|
| 0,70 | 74,9% | 62,7% | 87,1% | 217 | 75 |
| 0,50 | 77,8% | 80,1% | 75,6% | 116 | 142 |
| 0,40 | 78,6% | 87,5% | 69,8% | 73 | 176 |
| **0,388** (escolhido na validação) | **78,6%** | **88,3%** | **68,9%** | **68** | **181** |
| 0,30 | 76,7% | 93,3% | 60,1% | 39 | 232 |
| 0,20 | 74,1% | 96,6% | 51,7% | 20 | 281 |

Descer o limiar de 0,388 para 0,20 reduz as cardiomegalias perdidas de 68 para 20, ao custo de 100
alarmes falsos a mais. Em triagem, um ecocardiograma a mais custa menos que um coração aumentado
liberado como normal. É a mesma lógica da Fase 2: **o limiar é uma decisão clínica, não estatística.**

#### Protótipo em funcionamento

<p align="center">
<img src="assets/fase4/02_prototipo_web.png" alt="Protótipo web do CardioIA analisando uma cardiomegalia do teste" width=85%>
</p>

Exemplo `test_000014` (cardiomegalia real): os dois modelos concordam, a CNN com firmeza baixa (45,4%,
logo acima do limiar 0,39) e o ResNet50 com firmeza moderada (63,2%). O Grad-CAM do ResNet50 cobre a
área cardíaca, e o da CNN se concentra no mediastino.

| Limitação | Para onde vai |
|---|---|
| Rótulos do NIH extraídos dos laudos por mineração de texto (com ruído) | validar em um subconjunto revisado por radiologista |
| Classes balanceadas 1:1, longe da prevalência real | recalibrar o limiar com a prevalência do serviço |
| *Overfitting* no *fine-tuning* do ResNet50 | descongelar menos camadas, mais aumento de dados, backbone pré-treinado em radiografias (ex.: DenseNet121 do CheXNet) |
| Atenção da CNN fora do coração em parte dos casos | auditoria sistemática do Grad-CAM (% do calor na área cardíaca) |
| Sensibilidade a variações de contraste | testar com radiografias de outros aparelhos; aumento de dados com mais variação de contraste |
| Uma única patologia | multirrótulo com os 14 achados, ou integrar o ECG da Fase 1 |


---

## Fase 3 — Monitoramento contínuo (IoT, Edge, Fog e Cloud)

🔗 **Wokwi, Parte 1 (Edge):** [https://wokwi.com/projects/479771810533504001](https://wokwi.com/projects/479771810533504001)
🔗 **Wokwi, Parte 2 (MQTT):** [https://wokwi.com/projects/479772032963822593](https://wokwi.com/projects/479772032963822593)

A Fase 3 simula um **wearable cardíaco para monitoramento domiciliar pós-alta** e
percorre o caminho completo do dado em IoT aplicado à saúde:
**captura → processamento → transmissão → visualização → alerta**.

**Parte 1 — Edge Computing.** Um ESP32 no Wokwi lê um **DHT22** (temperatura e umidade)
e um **botão de batimento**: cada aperto é um batimento, e o ESP32 calcula o BPM pela
média dos últimos 5 intervalos entre batimentos. Uma chave deslizante simula a
conectividade Wi-Fi. Toda leitura é avaliada contra os limiares clínicos **no próprio
dispositivo**, e o LED vermelho acende mesmo sem rede. Depois, a leitura vai para uma fila
em **SPIFFS** (*store-and-forward*). Com a chave em "conectado", a fila é enviada pelo
`Serial.println` e o arquivo é apagado. Sem conexão, a coleta continua normalmente.

A capacidade da fila foi dimensionada pelo modelo de negócio: cobrir **uma noite inteira
offline**, ou seja, 8 h × 1 amostra a cada 2 s = **14.400 amostras (~430 KB)**. Ao atingir
o limite, o firmware descarta em lote 10% das amostras **normais** mais antigas e
**preserva as que tiveram alerta**: um episódio de taquicardia perdido não pode ser
recuperado depois.

**Parte 2 — Fog/Cloud.** O mesmo firmware passa a publicar em um broker **MQTT**
(HiveMQ). O dispositivo registra um **Last Will**: quando a cobertura cai, o broker publica
`offline` em nome dele, e o dashboard mostra que o paciente parou de ser monitorado em vez
de simplesmente parar de atualizar. No **Node-RED**, uma função de *fog* reavalia os
limiares e alimenta gráficos de BPM e temperatura, gauges, um LED virtual de alerta e
notificações. As leituras recuperadas da fila offline são separadas das leituras ao vivo:
uma amostra de 3 h atrás não acende o alerta agora. Ela aparece num painel próprio, que
informa, por exemplo, que houve taquicardia às 02:13 enquanto o aparelho estava sem rede.

| Limiar (definido pelo grupo) | Alerta |
|---|---|
| BPM > 120 | Taquicardia |
| BPM < 50 | Bradicardia |
| nenhum batimento em 5 s | Sem pulso |
| Temperatura > 38,0 °C | Febre |
| Temperatura < 35,0 °C | Hipotermia |

### 📄 Relatórios da Fase 3

Os relatórios entregues nesta fase estão em [`document/fase3/`](document/fase3/):

- **Parte 1 — Edge Computing:** [`document/fase3/relatorio_parte1_edge.md`](document/fase3/relatorio_parte1_edge.md).
  Descreve o fluxo de funcionamento, o armazenamento local em SPIFFS e a lógica de
  resiliência offline.
- **Parte 2 — Fog/Cloud:** [`document/fase3/relatorio_parte2_mqtt_dashboard.md`](document/fase3/relatorio_parte2_mqtt_dashboard.md).
  Descreve a comunicação MQTT, a configuração do broker e o dashboard Node-RED. A seção 9
  traz os prints.

### 🔧 Como executar a Fase 3

**Parte 1 — Wokwi (Edge)**

1. Em [wokwi.com](https://wokwi.com), crie um projeto **ESP32** e substitua `sketch.ino`
   e `diagram.json` pelos arquivos de `src/fase3/parte1_edge/`. Adicione também o
   `libraries.txt` (ou instale a biblioteca *DHT sensor library for ESPx* pela aba
   *Library Manager*).
2. Inicie a simulação e aperte o botão vermelho no ritmo de um coração (~1 vez/s = 60 bpm).
3. Mude a chave deslizante para alternar entre offline (a fila cresce) e online (a fila é
   enviada e o arquivo é apagado). Clique no DHT22 para alterar a temperatura.
4. Para ver a compactação da fila sem esperar 8 h, reduza `MAX_AMOSTRAS` para `20`.

**Parte 2 — Wokwi (MQTT) + Node-RED**

1. Crie outro projeto ESP32 no Wokwi com os arquivos de `src/fase3/parte2_mqtt/`
   (bibliotecas: *DHT sensor library for ESPx* e *PubSubClient*). O ESP32 usa a rede
   `Wokwi-GUEST` e o broker público `broker.hivemq.com:1883`.
2. Instale o Node-RED (`npm install -g node-red`) e rode `node-red`.
3. Em `http://localhost:1880`, abra *Menu → Manage palette → Install*, instale
   `node-red-dashboard` e depois importe `src/fase3/node-red/flows.json`
   (*Menu → Import*). Clique em **Deploy**.
4. Abra `http://localhost:1880/ui` e inicie a simulação no Wokwi.

> Para usar o **HiveMQ Cloud** (com TLS e autenticação) no lugar do broker público, veja a
> seção 5 do [relatório da Parte 2](document/fase3/relatorio_parte2_mqtt_dashboard.md#5-configuração-do-broker).
> O broker público serve para a demonstração, mas qualquer pessoa pode ler os tópicos:
> não use com dados reais.

**Tópicos MQTT**

| Tópico | Conteúdo |
|---|---|
| `cardioia/g69/p001/vitais` | JSON por leitura: `seq`, `ts`, `temp`, `umid`, `bpm`, `alertas`, `atrasado`, `pendentes` |
| `cardioia/g69/p001/status` | `online` / `offline` (retido; `offline` vem do Last Will) |

### 📊 Evidências

Os prints do circuito no Wokwi, do flow e do dashboard (estado normal, em alerta e
offline) estão em [`assets/fase3/`](assets/fase3/), listados na seção 9 do relatório da
Parte 2.


---

## Fase 2 — Diagnóstico automatizado (IA no estetoscópio digital)

🎥 **Vídeo de demonstração:** [https://youtu.be/xgy_ljhVqZA](https://youtu.be/xgy_ljhVqZA)

A **Fase 2 — Diagnóstico Automatizado** transforma o relato de um paciente,
escrito em texto livre, em duas respostas: **o que ele pode ter** e **se é grave**.

O projeto foi construído em duas abordagens deliberadamente diferentes, para que o
contraste entre elas seja ele próprio o aprendizado.

**Parte 1 — Extração de sintomas (abordagem simbólica).** Dez relatos escritos como um
paciente escreveria alimentam um extrator que identifica sintomas e propõe diagnósticos.
A base de conhecimento tem três camadas: 10 frases de entrada, um mapa com 63 regras no
formato `sintoma_1 · sintoma_2 · doença · peso · urgência`, e uma tabela de 162 expressões
coloquiais mapeadas para sintomas canônicos. Essa terceira camada é o que faz o sistema
funcionar com texto real — ninguém escreve "apresento palpitação", escrevem "sinto o
coração disparar". Uma regra só "fecha" quando os dois sintomas aparecem (peso × 2,0);
casamento parcial vale pouco (peso × 0,5), para que "dor no peito" sozinha não puxe um
infarto. O desempate é pelo número de regras fechadas, e a urgência adotada é sempre a
mais alta entre as regras acionadas — em triagem, erra-se para o lado seguro. Resultado:
100% de cobertura nos 10 relatos. O sistema distingue angina estável de infarto no mesmo
relato (o que desempata é a melhora com repouso) e exibe os diagnósticos diferenciais com
a evidência que sustentou cada um.

**Parte 2 — Classificador de risco (abordagem estatística).** Uma base de 205 frases
rotuladas como alto ou baixo risco é vetorizada com TF-IDF (unigramas e bigramas) e
usada para treinar três modelos. O Naive Bayes venceu, com 86,5% de acurácia e 80,8% de
recall em alto risco. A escolha do modelo foi feita por **recall**, não por acurácia,
porque os dois erros não custam a mesma coisa: um alarme falso gasta tempo de equipe;
um caso grave liberado vai para a fila comum.

O achado central da fase está na análise crítica: o modelo acerta, em parte, **pelo
motivo errado**. Ele aprendeu vocabulário e intensificadores, não fisiopatologia. Isso
está documentado com evidência no notebook e resumido na seção de resultados abaixo.

A Parte 1 sempre sabe explicar por que decidiu; a Parte 2 acerta mais, mas precisa ser
auditada para que se descubra por quê. É essa tensão — explicabilidade contra desempenho —
que define boa parte das decisões de IA aplicada à saúde.

### 🔧 Como executar a Fase 2

**Pré-requisitos**

| Item | Versão testada |
|------|----------------|
| Python | 3.11+ |
| pandas | 3.0 |
| scikit-learn | 1.9 |
| matplotlib | 3.11 |
| Jupyter Notebook | qualquer versão recente |

**Instalação**

```bash
git clone https://github.com/gabrielcoppola/cardio-ia.git cardioia-fiap
cd cardioia-fiap
pip install -r config/requirements.txt
```

**Parte 1: extração de sintomas**

```bash
python src/fase2/parte1_extracao/extrator_sintomas.py

# salvando o resultado em CSV
python src/fase2/parte1_extracao/extrator_sintomas.py --csv document/fase2/other/diagnosticos.csv

# analisando uma frase avulsa
python src/fase2/parte1_extracao/extrator_sintomas.py --frase "sinto dor no peito ao subir escadas"
```

O script localiza a pasta `src/fase2/dados` sozinho, subindo a árvore de diretórios — pode
ser executado da raiz do repositório ou de dentro de qualquer subpasta.

**Parte 2: classificador de risco**

```bash
jupyter notebook src/fase2/parte2_classificador/classificador_risco.ipynb
```

Execute as células na ordem (**Kernel → Restart & Run All**). Sem Jupyter instalado, abra
`document/fase2/classificador_risco.html` no navegador: o notebook está salvo com todas as
saídas e gráficos.

**Tudo de uma vez**

```bash
bash scripts/fase2_executar_tudo.sh
```

### 📊 Resultados e análise crítica

#### Parte 1 — exemplo de saída

```
PACIENTE 01
Relato: "Há dois dias sinto uma dor forte no peito que aperta quando subo escadas
         e melhora se eu paro para descansar."

Sintomas extraídos:
  - melhora com repouso   (do trecho: "paro para descansar")
  - dor no peito          (do trecho: "dor forte no peito")
  - subir escadas         (do trecho: "subo escadas")
  - aperto no torax       (do trecho: "aperta")

Hipótese principal: Angina Estavel        Pontuação: 17.5   Confiança: alta
  Conduta ... URGENTE - avaliação médica em até 24h
  Evidência . aperto no torax + melhora com repouso;
              dor no peito + subir escadas; dor no peito + melhora com repouso

  Diagnósticos diferenciais:
    - Infarto Agudo do Miocardio      8.0 pts
    - Angina Instavel                 3.0 pts
```

Cobertura de **100%**. Triagem resultante: 2 emergências, 5 urgentes, 3 de rotina.

#### Parte 2 — desempenho

| Modelo | Acurácia | Recall alto risco |
|--------|----------|-------------------|
| **Naive Bayes** (escolhido) | **86,5%** | **80,8%** |
| Regressão Logística | 84,6% | 76,9% |
| Árvore de Decisão | 73,1% | 61,5% |

Validação cruzada (5 divisões): **80,0% (±6,4%)** — a faixa honesta de desempenho.

<p align="center">
<img src="assets/fase2/matriz_confusao.png" alt="Matriz de confusão" width=45%>
</p>

Cinco casos graves passaram como baixo risco. Em triagem real isso é inaceitável sem
revisão humana — daí a zona cinzenta implementada na função `triar()` do notebook.

#### O achado: o modelo acerta pelo motivo errado

<p align="center">
<img src="assets/fase2/termos_decisivos.png" alt="Termos mais decisivos para o classificador" width=62%>
</p>

Os termos que mais empurram para **baixo risco** não são clínicos: são
*"leve"*, *"pouco"*, *"quando"*, *"quero"*. O modelo aprendeu a **intensidade do
advérbio**, não a gravidade do quadro. Do outro lado, "peito" aparece em 40,6% das frases
graves contra 11,5% das leves — um atalho lexical clássico.

Os erros no conjunto de teste confirmam, nas duas direções:

| Erro | Frase | O que revela |
|------|-------|--------------|
| falso **positivo** | *"mancha vermelha no braço sem dor nem febre"* | "braço" é termo forte da classe grave (vem de "irradia para o braço esquerdo") — e aqui não significa nada |
| falso **positivo** | *"pressão 12 por 8 na consulta de rotina"* | escalada pela palavra "pressão", ignorando que o valor é normal |
| falso **negativo** | *"ganhei quatro quilos em cinco dias e estou inchado"* | retenção hídrica — sinal clássico de IC descompensada, sem o vocabulário dominante |
| falso **negativo** | *"tive dois desmaios essa semana sem motivo aparente"* | síncope de repetição, urgente por definição |
| falso **negativo** | *"meu pulso está muito lento e estou com sono o dia todo"* | bradicardia sintomática |

#### Um segundo achado, metodológico

Escrevemos seis frases adversariais **de propósito** para derrubar o modelo — e ele
**passou nas seis**. Foram os erros reais do conjunto de teste que expuseram o problema,
sem esforço nenhum.

A lição ficou registrada no notebook em vez de ser apagada: quem escreve o teste do
próprio modelo tende a testar o viés que **imagina** ter, não o que o modelo **tem**.
Olhar os erros é mais honesto do que prever onde eles estariam.

#### O limiar de decisão é uma decisão clínica, não estatística

| Limiar | Acurácia | Recall alto risco | Casos graves perdidos | Alarmes falsos |
|--------|----------|-------------------|----------------------|----------------|
| 0,50 | 86,5% | 80,8% | **5** | 2 |
| 0,40 | 76,9% | 88,5% | 3 | 9 |
| 0,35 | 75,0% | 96,2% | **1** | 12 |
| 0,25 | 57,7% | 100,0% | **0** | 22 |

Cada linha é uma política de triagem diferente. Escolher uma é decidir quantos alarmes
falsos o serviço aguenta para não perder um infarto — conversa com o corpo clínico, não
com o time de dados sozinho.

#### Ligação com a Fase 1 e próximos passos

Na Fase 1 o achado foi que a coluna `target` do dataset estava **invertida** em relação à
convenção do UCI. Aqui, que o modelo acerta em parte pelo vocabulário. Mesmo tipo de
problema: **o número bonito na tela não prova que o sistema entendeu a questão.**

| Limitação atual | Para onde vai |
|-----------------|---------------|
| Atalho lexical | ampliar a base com dor torácica benigna e quadros graves sem dor |
| TF-IDF não entende contexto | *embeddings* em português (BERTimbau) |
| Sem explicabilidade | SHAP/LIME mostrando ao profissional qual trecho pesou |
| 1 em 5 casos graves perdidos | limiar calibrado com o corpo clínico + revisão humana |
| Métrica agregada esconde desigualdade | reportar desempenho **estratificado** por perfil |


---

## 📁 Estrutura de pastas

Dentre os arquivos e pastas presentes na raiz do projeto, definem-se:

- <b>.github</b>: Nesta pasta ficarão os arquivos de configuração específicos do GitHub que ajudam a gerenciar e automatizar processos no repositório.

- <b>assets</b>: aqui estão os arquivos relacionados a elementos não-estruturados deste repositório, como imagens. Contém o logo da FIAP e uma subpasta por fase: em `fase2/`, os gráficos gerados pelo notebook; em `fase3/`, os prints do Wokwi, do flow e do dashboard; em `fase4/`, as figuras e prints de métricas gerados pelos notebooks de visão computacional.

- <b>config</b>: Posicione aqui arquivos de configuração que são usados para definir parâmetros e ajustes do projeto. Contém o `requirements.txt` com as versões das bibliotecas Python.

- <b>document</b>: aqui estão todos os documentos do projeto que as atividades poderão pedir, em uma subpasta por fase. Em `fase4/`, o relatório de pré-processamento (Markdown e PDF) e os dois notebooks renderizados em HTML. Em `fase3/`, os relatórios das Partes 1 e 2. Em `fase2/`, o notebook renderizado (`classificador_risco.html`, abre sem Jupyter), o roteiro do vídeo e, na subpasta "other", a saída completa da Parte 1 e o resultado em formato tabular.

- <b>scripts</b>: Posicione aqui scripts auxiliares para tarefas específicas do seu projeto. Contém o `fase2_executar_tudo.sh` e o `fase4_executar_tudo.sh`, que rodam cada fase de ponta a ponta.

- <b>src</b>: Todo o código fonte criado para o desenvolvimento do projeto ao longo das 7 fases, em uma subpasta por fase. Em `fase4/`: `parte1_preprocessamento/` e `parte2_classificacao/` (notebooks Colab) e `prototipo/` (aplicação Flask com Grad-CAM). Em `fase3/`: o firmware do ESP32 de cada parte (com o circuito do Wokwi) e o flow do Node-RED. Em `fase2/`: `dados/` (as quatro bases), `parte1_extracao/` (extrator de sintomas) e `parte2_classificador/` (notebook do classificador).

- <b>README.md</b>: arquivo que serve como guia e explicação geral sobre o projeto (o mesmo que você está lendo agora).

```
cardioia-fiap/
├── .github/
├── assets/
│   ├── logo-fiap.png
│   ├── fase2/
│   │   ├── matriz_confusao.png
│   │   └── termos_decisivos.png
│   ├── fase3/                          prints do Wokwi, do flow e do dashboard
│   └── fase4/                          figuras do pipeline, métricas, ROC e Grad-CAM
├── config/
│   └── requirements.txt
├── document/
│   ├── fase2/
│   │   ├── ROTEIRO_VIDEO.md
│   │   ├── classificador_risco.html
│   │   └── other/
│   │       ├── diagnosticos.csv
│   │       └── relatorio_parte1.txt
│   ├── fase3/
│   │   ├── relatorio_parte1_edge.md          relatório da Parte 1 (Edge)
│   │   └── relatorio_parte2_mqtt_dashboard.md  relatório da Parte 2 (MQTT + dashboard)
│   └── fase4/
│       ├── 01_preprocessamento_imagens.html      notebook da Parte 1 renderizado
│       ├── 02_classificacao_cnn.html             notebook da Parte 2 renderizado
│       ├── relatorio_parte1_preprocessamento.md  relatório da Parte 1 (pré-processamento)
│       └── relatorio_parte1_preprocessamento.pdf
├── scripts/
│   ├── fase2_executar_tudo.sh
│   └── fase4_executar_tudo.sh
├── src/
│   ├── fase2/
│   │   ├── dados/
│   │   │   ├── frases_pacientes.txt    Parte 1 — 10 relatos de pacientes
│   │   │   ├── mapa_conhecimento.csv   Parte 1 — ontologia (63 regras)
│   │   │   ├── sinonimos.csv           Parte 1 — 162 expressões → sintoma canônico
│   │   │   └── frases_risco.csv        Parte 2 — 205 frases rotuladas
│   │   ├── parte1_extracao/
│   │   │   └── extrator_sintomas.py
│   │   └── parte2_classificador/
│   │       └── classificador_risco.ipynb
│   ├── fase3/
│   │   ├── parte1_edge/                ESP32: coleta, alertas locais e fila offline
│   │   │   ├── sketch.ino
│   │   │   ├── diagram.json
│   │   │   └── libraries.txt
│   │   ├── parte2_mqtt/                ESP32: + Wi-Fi, MQTT, Last Will e NTP
│   │   │   ├── sketch.ino
│   │   │   ├── diagram.json
│   │   │   └── libraries.txt
│   │   └── node-red/
│   │       └── flows.json              dashboard: gráficos, gauges, alerta e notificação
│   └── fase4/
│       ├── parte1_preprocessamento/
│       │   └── 01_preprocessamento_imagens.ipynb   NIH ChestX-ray14 → 224 px, CLAHE, splits
│       ├── parte2_classificacao/
│       │   └── 02_classificacao_cnn.ipynb          CNN do zero × ResNet50, métricas, Grad-CAM
│       └── prototipo/                  interface web Flask + API JSON
│           ├── app.py
│           ├── cardioia_visao.py       pré-processamento e Grad-CAM (fonte única)
│           ├── templates/index.html
│           ├── static/                 estilo e exemplos do conjunto de teste
│           └── modelos/                metadata.json + modelos .keras
├── .gitattributes
├── .gitignore
└── README.md
```


## 🗃 Histórico de lançamentos

* 0.4.0 - 03/12/2026
    * Fase 4 completa: pré-processamento do NIH ChestX-ray14 (Cardiomegalia × Normal), CNN do zero, Transfer Learning com ResNet50 e Grad-CAM
    * Protótipo web em Flask com API JSON e relatório de pré-processamento
    * Notebooks executados no Colab (com saídas) e renderizados em HTML
    * Identificação corrigida para Grupo 69
* 0.3.0 - 03/11/2026
    * Fase 3 completa: wearable ESP32 com fila offline em SPIFFS (Parte 1) e MQTT + dashboard Node-RED (Parte 2)
    * Repositório renomeado para `cardioia-fiap` e reorganizado com uma subpasta por fase
* 0.2.0 - 06/10/2026
    * Reorganização do repositório no template oficial FIAP
    * Gráficos exportados para `assets` e notebook renderizado em `document`
* 0.1.0 - 06/10/2026
    * Fase 2 completa: extrator de sintomas (Parte 1) e classificador de risco (Parte 2)
    * Mapa de conhecimento com 63 regras e 162 expressões mapeadas
    * Base de 205 frases rotuladas, TF-IDF e comparação de três modelos
    * Análise de viés, teste adversarial e calibração de limiar


## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
