# Mister Wiz Challenge · Ômega Fitness

Jogo de inglês da **Mister Wiz Escola de Líderes** para a **Academia Ômega Fitness** ([@omegafitness.academia](https://www.instagram.com/omegafitness.academia/)).
O aluno escaneia o QR Code na academia, joga 20 exercícios em 3 níveis (Warm-Up → Training Day → Omega Mode) e, com 14 acertos, ganha um voucher de **4 aulas experimentais na Mister Wiz**.

- Modos **Clássico** (`?modo=classico`) e **Desafiador** (`?modo=desafiador`, 25 s por exercício, pontos ×1,5)
- Áudios neurais grátis em inglês (edge-tts, `en-US-GuyNeural`)
- Publicação: Netlify (site) + n8n (link do jogo e recebimento dos resultados)

## Estrutura

| Caminho | O que é |
|---|---|
| `fonte/game-src.html` | O jogo (layout, conteúdo e regras). O bloco `CONFIG` no topo tem prêmio, acertos mínimos e tempos. |
| `fonte/build.py` | Gera os áudios e monta `publicar/`, a versão offline e o workflow do n8n |
| `fonte/logo-omega.jpg` | Logo da Ômega (o build embute no HTML) |
| `publicar/` | Site pronto para arrastar no Netlify |
| `jogo-completo-offline.html` | Jogo inteiro num arquivo só (sem internet / WhatsApp) |
| `n8n-omega-challenge.json` | Workflow do n8n (abaixo de 25 mil caracteres) |
| `lista-de-audios.csv` | Lista de todos os áudios gerados |
| `PROMPT-MESTRE.md` | O racional do jogo (didática, níveis, visual) |
| `PASSO-A-PASSO-N8N.md` | Como publicar no Netlify e no n8n |

## Gerar de novo depois de mudar o jogo

```
pip install edge-tts truststore
python fonte/build.py
```

Use `python fonte/build.py --force` para regravar todos os MP3.
