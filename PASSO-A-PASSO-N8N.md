# Passo a passo — publicar o Mister Wiz Challenge · Ômega Fitness

## 1. Gerar os arquivos (uma vez, ou sempre que mudar o jogo)

No computador com Python instalado, na pasta do projeto:

```
pip install edge-tts truststore
python fonte/build.py
```

Ele cria, na pasta do projeto:

- `publicar/` → o site (index.html + audio/)
- `jogo-completo-offline.html` → o jogo inteiro num arquivo só (abre sem internet, dá para mandar no WhatsApp)
- `n8n-omega-challenge.json` → o workflow do n8n
- `lista-de-audios.csv` → todos os áudios gerados

## 2. Hospedar no Netlify (grátis)

1. Entre em https://app.netlify.com/drop
2. Arraste a pasta **`publicar`** inteira para a página.
3. Copie o endereço que aparecer (ex.: `https://omega-challenge.netlify.app`).
4. Teste: abra o endereço no celular e jogue uma rodada.

## 3. Importar no n8n

1. No n8n: **Workflows → Import from File** → escolha `n8n-omega-challenge.json`.
2. Abra o nó **Configuração** e troque `https://SEU-SITE.netlify.app` pelo endereço do passo 2.
3. Salve e clique em **Active** (ligado).
4. (Opcional) Depois do nó **Organizar dados**, ligue um Google Sheets / planilha para guardar nome, WhatsApp, pontos e voucher de cada jogador.

## 4. Os dois links (e os dois QR Codes)

Troque `SEU-N8N` pelo endereço do seu n8n:

- **Clássico:** `https://SEU-N8N/webhook/omega-challenge?modo=classico`
- **Desafiador:** `https://SEU-N8N/webhook/omega-challenge?modo=desafiador`

Gere um QR Code para cada link e coloque na recepção da Ômega Fitness.

## 5. Como resgatar o prêmio

O jogador que fizer 14 de 20 acertos vê o voucher **4 AULAS EXPERIMENTAIS na Mister Wiz** com um código `OMEGA-xxxx`, válido por 30 dias. Se ele digitar o WhatsApp, o n8n recebe nome + telefone + código, e a Mister Wiz pode chamar para agendar.

## Mudar alguma coisa

Tudo que muda fica no começo do `fonte/game-src.html`, no bloco **CONFIG** (prêmio, acertos mínimos, tempo do Desafiador, @ do Instagram). Depois de mudar, rode `python fonte/build.py` de novo e suba a pasta `publicar` outra vez no Netlify.
