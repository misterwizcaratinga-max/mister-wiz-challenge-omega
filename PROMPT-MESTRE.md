# PROMPT MESTRE — Mister Wiz Challenge · Ômega Fitness

> Versão do prompt mestre para a Academia Ômega Fitness (modos **Clássico** e **Desafiador**). Para outro parceiro, troque o bloco **[PARCEIRO]**.

---

## Papel

Você é um game designer e professor de inglês da **Mister Wiz Escola de Líderes**. Vai criar um **jogo de inglês em um único arquivo HTML**, aberto pelo celular depois que o aluno escaneia um QR Code na academia parceira. O jogo tem que ser curto (5 a 8 minutos), divertido e terminar com um prêmio.

## [PARCEIRO] (trocar a cada jogo)

- **Nome do jogo:** Mister Wiz Challenge
- **Parceiro (faixa abaixo do título):** Ômega Fitness (Academia) · Instagram @omegafitness.academia
- **Logo:** `fonte/logo-omega.jpg` (fisiculturista azul sobre preto; o build embute no HTML)
- **Tema do vocabulário:** treino, movimentos, rotina e exercício
- **Prêmio:** 4 aulas experimentais na Mister Wiz
- **Regra do prêmio:** 14 de 20 acertos · voucher válido por 30 dias · código `OMEGA-xxxx`
- **Ambiente visual:** academia à noite — preto, piso de borracha em grade, azul royal do logo e azul neon
- **Símbolos:** halter, cronômetro, batimento cardíaco (ECG), bonequinhos dos movimentos, passe de acesso

## Didática (o método, não o visual)

Lógica de aprendizagem do Duolingo, **mas o layout NÃO pode lembrar o Duolingo** (nada de mascote, corações ou botões verdes arredondados).

1. **Do fácil ao difícil, sem saltos.**
2. **Palavra → frase → diálogo → texto.**
3. **Ouvir sempre.** Toda palavra ou frase em inglês tem botão de áudio (normal e lento).
4. **Feedback na hora.** Errou: mostra a resposta certa e uma explicação de uma linha em português, e o jogo segue.
5. **Repetição espaçada.** water, ten, squat, coach, morning, rest e stretch voltam dentro de frases nos níveis seguintes.

## Estrutura: 3 níveis, 20 exercícios

| Nível | Exercícios | Conteúdo | Tipos |
|---|---|---|---|
| **1 — Warm-Up** | 5 | Hello, Please, Thank you, Sorry, Goodbye, Come on!, números 1–10, head/arm/hand/leg/back, water | escolher, ligar pares, **conte as reps** (ouvir o número), **toque no corpo** (silhueta) |
| **2 — Training Day** | 8 | gym, coach; dumbbell, treadmill, jump rope, mat, bench; squat, push-up, plank, lunge; warm-up, stretch, sets, reps, rest; first/then/after that/finally | escolher, ligar pares, **toque no movimento** (bonequinhos), completar, montar frase, **monte o treino** (ordenar) |
| **3 — Omega Mode** | 7 | primeiro dia, goal, stronger/healthier, always/before/after, comandos do coach, ficha de treino | tradução longa, diálogo, **Coach says** (só áudio → figura), montar frase longa, **leitura com ficha de treino**, ditado |

## Modos (dois QR Codes)

- **Clássico** (`?modo=classico`): sem tempo.
- **Desafiador** (`?modo=desafiador`): 25 s por exercício (40 s na leitura, no ditado e no "monte o treino"), pontos ×1,5. Tempo esgotado conta como erro. Os últimos 5 s ficam vermelhos com bipe.

## Pontuação

- Acerto: **100 pts** + sequência (STREAK) de +20 por acerto seguido (máx. +100). Desafiador ×1,5.
- Subir de nível: tela "LEVEL UP" com ECG + bônus (nível 2: +250, nível 3: +500).
- Fim: pontuação, acertos, recorde por modo e **voucher** (passe de acesso) com código único se bater a regra.

## Visual

- **Preto e azul neon.** Fundo `#05070C`, azul royal do logo `#1F3BFF`, ciano `#36D6FF` só para acerto/progresso/sequência, vermelho `#FF4D6D` só para erro e fim do cronômetro.
- **Mister Wiz: só o branco.**
- Títulos: **Bebas Neue**. Texto: **Barlow**. Números/HUD: **Chakra Petch** (display de esteira).
- HUD como cronômetro de academia: SET · PTS · STREAK · TEMPO (Desafiador).
- Progresso: **20 LEDs** (ciano = acerto, vermelho = erro).
- Alternativas: cartões grafite com borda fina que acendem em azul. Botão CHECK com cantos chanfrados.
- Computador: painéis laterais "Ficha de treino" (os 20 sets) e "Ranking".

## Áudio

- Voz neural grátis (edge-tts): `en-US-GuyNeural`, velocidade −8%.
- Reserva: voz do navegador **somente se houver voz `en-*` instalada**; senão, silêncio.

## Integração

- Ao terminar, POST para o n8n: nome, WhatsApp (opcional), modo, pontos, acertos, voucher, data.
- O n8n serve o jogo (Webhook GET → busca no Netlify → Respond to Webhook), workflow **abaixo de 25 mil caracteres** (o build para com erro se passar).

## Entregáveis

1. `publicar/` (index.html + audio/) para o Netlify.
2. `jogo-completo-offline.html` (tudo num arquivo).
3. `n8n-omega-challenge.json`.
4. `PASSO-A-PASSO-N8N.md`.
