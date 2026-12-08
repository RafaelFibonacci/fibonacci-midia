#!/usr/bin/env python3
"""Fibonacci Investimentos · imagens do Gemini (Nano Banana) sem depender do Mac.

Pedido aprovado pelo Rafael em 08/12/2026. O Diretor de Imagem (tarefa na nuvem) grava um pedido em
pedidos/imagem/<id>.json com {"id", "prompt", "ratio", "nome"}; este script, rodado pelo GitHub Actions,
gera a imagem com a chave guardada no segredo GEMINI_API_KEY, salva em ia/<nome>.jpg (JPEG 90, até 2400 px)
e move o pedido para pedidos/feitos/<id>.json com o resultado. Nunca apaga nem reescreve imagens já existentes.
"""
import base64, glob, io, json, os, subprocess, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

MODELO = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3-pro-image-preview")
CHAVE = os.environ.get("GEMINI_API_KEY", "")
RATIOS = {"1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"}
RAW = "https://raw.githubusercontent.com/RafaelFibonacci/fibonacci-midia/main/ia/"


def agora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gerar(prompt, ratio):
    corpo = {"contents": [{"parts": [{"text": prompt}]}],
             "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": ratio, "imageSize": "2K"}}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODELO,
                                 data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": CHAVE})
    with urllib.request.urlopen(req, timeout=240) as r:
        resp = json.load(r)
    for c in resp.get("candidates") or []:
        for p in (c.get("content") or {}).get("parts") or []:
            d = p.get("inlineData") or p.get("inline_data")
            if d and d.get("data"):
                return base64.b64decode(d["data"])
    raise RuntimeError("o Gemini não devolveu imagem (%s)" % json.dumps(resp)[:300])


def main():
    if not CHAVE:
        print("Sem o segredo GEMINI_API_KEY"); sys.exit(1)
    from PIL import Image
    feitos = 0
    for f in sorted(glob.glob("pedidos/imagem/*.json"))[:6]:
        p = json.load(open(f, encoding="utf-8"))
        pid = str(p.get("id") or os.path.basename(f)[:-5])
        nome = os.path.basename(str(p.get("nome") or pid)).replace(" ", "-")
        if not nome.endswith(".jpg"):
            nome += ".jpg"
        destino = os.path.join("ia", nome)
        res = {"id": pid, "pedido": p, "em": agora()}
        try:
            if os.path.exists(destino):
                raise RuntimeError("já existe uma imagem com esse nome")
            ratio = p.get("ratio") if p.get("ratio") in RATIOS else "16:9"
            dados = None
            for tent in range(2):
                try:
                    dados = gerar(str(p.get("prompt") or ""), ratio); break
                except urllib.error.HTTPError as e:
                    msg = e.read().decode(errors="ignore")[:300]
                    if tent or e.code not in (429, 500, 503):
                        raise RuntimeError("Gemini respondeu %s: %s" % (e.code, msg))
                    time.sleep(20)
            im = Image.open(io.BytesIO(dados)).convert("RGB"); im.thumbnail((2400, 2400)); im.save(destino, "JPEG", quality=90)
            res.update({"ok": True, "arquivo": destino, "link": RAW + nome})
        except Exception as e:
            res.update({"ok": False, "erro": str(e)[:400]})
        json.dump(res, open(os.path.join("pedidos/feitos", pid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        subprocess.run(["git", "rm", "-q", f], check=True)
        feitos += 1
        print(pid, "ok" if res.get("ok") else res.get("erro"))
    print("pedidos atendidos:", feitos)


if __name__ == "__main__":
    main()
