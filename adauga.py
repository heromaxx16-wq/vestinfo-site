#!/usr/bin/env python3
"""Adauga o stire pe site. Rulare: python3 adauga.py stire.json coperta_4x5.(png|jpg) FOLDER_MAIN
stire.json: slug, data (ISO cu +02:00/+03:00), tag, titlu, credit, text (lista de paragrafe)"""
import json,re,shutil,subprocess,sys
from datetime import datetime
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent; n=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); main=Path(sys.argv[3]).resolve()
assert set(n)=={"slug","data","tag","titlu","credit","text"},sorted(n)
assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*",n["slug"]) and len(n["slug"])<=70
assert datetime.fromisoformat(n["data"]).tzinfo and isinstance(n["text"],list) and all(isinstance(p,str) and p.strip() for p in n["text"])
assert not re.search(r"#\w|https?://","".join(n["text"])),"fara hashtaguri si linkuri"
assert (main/"index.html").exists() and (main/".git").exists()
S=R/"stiri.json"; L=json.loads(S.read_text(encoding="utf-8"))
if any(x["slug"]==n["slug"] for x in L): sys.exit("Stirea exista deja: "+n["slug"])
im=Image.open(sys.argv[2]).convert("RGB"); assert abs(im.width/im.height-0.8)<.01,"coperta trebuie sa fie 4:5"
n["poza"]=n["slug"]+".jpg"; im.resize((1080,1350)).crop((0,0,1080,607)).save(R/"img/stiri"/n["poza"],quality=85)
S.write_text(json.dumps([n]+L,ensure_ascii=False,indent=1),encoding="utf-8")
subprocess.run([sys.executable,str(R/"build.py")],check=True)
shutil.copytree(R/"public",main,dirs_exist_ok=True); print("OK stiri/"+n["slug"]+".html")
