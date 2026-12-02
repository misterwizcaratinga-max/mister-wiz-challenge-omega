"""
Mister Wiz Challenge · Ômega Fitness — build

1. Lê todos os textos em inglês do jogo (campos audio: e pares do "Ligue os pares")
2. Gera um MP3 por texto com voz neural Microsoft (edge-tts, grátis, sem chave): en-US-GuyNeural
3. Embute o logo da Ômega (logo-omega.jpg) dentro do HTML
4. Monta:
   ../jogo-completo-offline.html   (um arquivo só, áudios dentro)
   ../publicar/                    (index.html + audio/ -> vai para o Netlify)
   ../n8n-omega-challenge.json     (workflow do n8n, abaixo de 25 mil caracteres)

Uso: pip install edge-tts truststore   e depois   python build.py   (--force regrava os MP3)
"""
import asyncio, base64, csv, hashlib, json, re, sys, unicodedata
from pathlib import Path

try:  # usa os certificados do Windows (evita "CERTIFICATE_VERIFY_FAILED" com certifi desatualizado/antivírus)
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
AUDIO_DIR = OUT / "audio"
SRC = HERE / "game-src.html"
LOGO = HERE / "logo-omega.jpg"

VOICE = "en-US-GuyNeural"            # voz do coach (americana, masculina, clara)
FALLBACK_VOICES = ["en-US-ChristopherNeural", "en-US-AndrewNeural"]
RATE = "-8%"                          # um pouco mais devagar para quem está aprendendo

# palavras tocadas ao tocar nas alternativas do exercício "Ouça e toque no número"
EXTRA = ["Three", "Six", "Ten"]

PATH_GET = "omega-challenge"
PATH_POST = "omega-challenge-resultado"


def slug(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def fname(t: str) -> str:
    s = slug(t)
    # nomes curtos: o Windows trava caminhos com mais de 260 caracteres
    return (s if len(s) <= 36 else s[:27] + "-" + hashlib.md5(s.encode()).hexdigest()[:8]) + ".mp3"


def collect(html: str) -> list[str]:
    data = html.split("/*__DATA_START__*/")[1].split("/*__DATA_END__*/")[0]
    texts = []
    texts += [m.replace("\\'", "'") for m in re.findall(r"audio:'((?:[^'\\]|\\.)*)'", data)]
    texts += re.findall(r'audio:"([^"]*)"', data)
    texts += re.findall(r"\['([^']+)','[^']+'\]", data)  # pares [inglês, português]
    texts += EXTRA
    seen, out = set(), []
    for t in texts:
        if slug(t) not in seen:
            seen.add(slug(t)); out.append(t)
    return out


async def tts(text: str, path: Path):
    last = None
    for voice in [VOICE] + FALLBACK_VOICES:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, voice, rate=RATE).save(str(path))
                if path.stat().st_size > 1000:
                    return voice
            except Exception as e:  # o serviço às vezes recusa; tenta de novo
                last = e
            await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Falhou: {text!r} ({last})")


async def main():
    html = SRC.read_text(encoding="utf-8")
    # logo embutido (13 KB) — funciona offline, no Netlify e servido pelo n8n
    logo_uri = "data:image/jpeg;base64," + base64.b64encode(LOGO.read_bytes()).decode()
    html = html.replace("LOGO: 'logo-omega.jpg'", f"LOGO: '{logo_uri}'")

    texts = collect(html)
    AUDIO_DIR.mkdir(exist_ok=True)
    rows, audio_map, audio_files = [], {}, {}
    for i, t in enumerate(texts, 1):
        p = AUDIO_DIR / fname(t)
        voice = VOICE
        if not p.exists() or p.stat().st_size < 1000 or "--force" in sys.argv:
            voice = await tts(t, p)
        print(f"[{i:02}/{len(texts)}] {voice:24} {t}")
        audio_files[slug(t)] = "audio/" + p.name
        audio_map[slug(t)] = "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode()
        rows.append({"arquivo": p.name, "texto": t, "voz": voice})

    with open(OUT / "lista-de-audios.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["arquivo", "texto", "voz"], delimiter=";")
        w.writeheader(); w.writerows(rows)

    marker = "/*__AUDIO__*/window.AUDIO = window.AUDIO || {};"
    # 1) versão completa offline (áudios dentro) — para abrir sem internet ou mandar por WhatsApp
    final = html.replace(marker, "window.AUDIO = " + json.dumps(audio_map, separators=(",", ":")) + ";")
    (OUT / "jogo-completo-offline.html").write_text(final, encoding="utf-8")

    # 2) pasta publicar/ — é ESSA que vai para a hospedagem grátis (Netlify)
    leve = html.replace(marker, "window.AUDIO = " + json.dumps(audio_files, separators=(",", ":")) + ";")
    pub = OUT / "publicar"
    if pub.exists():  # apaga só os arquivos (o OneDrive às vezes trava a remoção de pastas)
        for f in pub.rglob("*"):
            if f.is_file():
                f.unlink()
    (pub / "audio").mkdir(parents=True, exist_ok=True)
    (pub / "index.html").write_text(leve, encoding="utf-8")
    for r in rows:
        (pub / "audio" / r["arquivo"]).write_bytes((AUDIO_DIR / r["arquivo"]).read_bytes())
    print(f"\npublicar/index.html: {len(leve)/1024:.0f} KB + {len(rows)} áudios · offline: {len(final)/1024:.0f} KB")

    # 3) workflow do n8n — pequeno: busca o jogo na hospedagem e entrega no link do n8n
    code = r"""// Prepara o jogo para ser servido pelo link do n8n
const site = String($('Configuração').first().json.site).replace(/\/+$/, '');
const req = $('Abrir jogo (GET)').first().json;
const h = req.headers || {};
const host = h['x-forwarded-host'] || h.host;
const proto = String(h['x-forwarded-proto'] || 'https').split(',')[0];
const modo = String((req.query && req.query.modo) || '').replace(/[^a-z]/gi, '');
let html = String($input.first().json.data);
html = html
  .replace('<head>', `<head><base href="${site}/">`)   // áudios vêm da hospedagem
  .replace("WEBHOOK: ''", `WEBHOOK: '${proto}://${host}/webhook/""" + PATH_POST + r"""'`)
  .replace("MODO_PADRAO: ''", `MODO_PADRAO: '${modo}'`);
return [{ json: { html } }];"""
    wf = {
        "name": "Mister Wiz Challenge - Omega Fitness",
        "nodes": [
            {"parameters": {"path": PATH_GET, "responseMode": "responseNode", "options": {}},
             "id": "w1", "name": "Abrir jogo (GET)", "type": "n8n-nodes-base.webhook", "typeVersion": 2,
             "position": [0, 0], "webhookId": PATH_GET + "-get"},
            {"parameters": {"assignments": {"assignments": [
                {"id": "s1", "name": "site", "value": "https://SEU-SITE.netlify.app", "type": "string"}]}, "options": {}},
             "id": "w5", "name": "Configuração", "type": "n8n-nodes-base.set", "typeVersion": 3.4, "position": [220, 0]},
            {"parameters": {"url": r"={{ $json.site.replace(/\/+$/, '') }}/index.html", "options": {
                "response": {"response": {"responseFormat": "text", "outputPropertyName": "data"}}}},
             "id": "w6", "name": "Buscar o jogo", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [440, 0]},
            {"parameters": {"jsCode": code}, "id": "w7", "name": "Preparar jogo", "type": "n8n-nodes-base.code",
             "typeVersion": 2, "position": [660, 0]},
            {"parameters": {"respondWith": "text", "responseBody": "={{ $json.html }}",
                            "options": {"responseCode": 200, "responseHeaders": {"entries": [
                                {"name": "Content-Type", "value": "text/html; charset=utf-8"}]}}},
             "id": "w2", "name": "Enviar o jogo (HTML)", "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.1,
             "position": [880, 0]},
            {"parameters": {"httpMethod": "POST", "path": PATH_POST, "options": {"allowedOrigins": "*"}},
             "id": "w3", "name": "Receber resultado (POST)", "type": "n8n-nodes-base.webhook", "typeVersion": 2,
             "position": [0, 260], "webhookId": PATH_POST + "-post"},
            {"parameters": {"assignments": {"assignments": [
                {"id": f"a{k}", "name": k, "value": "={{ $json.body." + k + " }}", "type": "string"}
                for k in ["data", "nome", "whatsapp", "modo", "pontos", "acertos", "ganhou", "voucher",
                          "maior_sequencia", "duracao_seg", "erros", "id", "origem"]]}, "options": {}},
             "id": "w4", "name": "Organizar dados", "type": "n8n-nodes-base.set", "typeVersion": 3.4,
             "position": [220, 260]},
        ],
        "connections": {
            "Abrir jogo (GET)": {"main": [[{"node": "Configuração", "type": "main", "index": 0}]]},
            "Configuração": {"main": [[{"node": "Buscar o jogo", "type": "main", "index": 0}]]},
            "Buscar o jogo": {"main": [[{"node": "Preparar jogo", "type": "main", "index": 0}]]},
            "Preparar jogo": {"main": [[{"node": "Enviar o jogo (HTML)", "type": "main", "index": 0}]]},
            "Receber resultado (POST)": {"main": [[{"node": "Organizar dados", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
        "pinData": {},
    }
    txt = json.dumps(wf, ensure_ascii=False, indent=1)
    (OUT / "n8n-omega-challenge.json").write_text(txt, encoding="utf-8")
    print(f"n8n-omega-challenge.json: {len(txt):,} caracteres (limite 25.000)")
    if len(txt) >= 25000:
        raise SystemExit("ERRO: workflow passou de 25.000 caracteres")


asyncio.run(main())
