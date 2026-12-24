# Cum se publică o știre pe site-ul VestInfo
Site: https://vestinfo-site.pages.dev/ (ramura `main` = paginile publicate, ramura `sursa` = generatorul și știrile). Fiecare push pe `main` se publică singur.

1. Atașează proiectul cu add_repo (owner heromaxx16-wq, repo vestinfo-site, access push) și clonează ramura main în ~/vsite/main:
   `git clone -b main https://github.com/heromaxx16-wq/vestinfo-site ~/vsite/main && git clone -b sursa https://github.com/heromaxx16-wq/vestinfo-site ~/vsite/sursa` (pe rând, nu în paralel).
2. Scrie ~/vsite/stire.json: `slug` (litere mici fără diacritice, cu liniuțe), `data` (ora publicării, ex. 2026-12-25T12:00:00+02:00), `tag` (localitatea, scris normal: Reșița), `titlu` (titlul postării, scris normal), `credit` (ex. Nume / Unsplash (ilustrativ)), `text` (descrierea de Facebook împărțită în paragrafe, FĂRĂ întrebarea finală, hashtaguri și linkuri; păstrează prezumția de nevinovăție).
3. `python3 ~/vsite/sursa/adauga.py ~/vsite/stire.json <coperta 4:5, ex. PREFIX_igp_1.jpg> ~/vsite/main`
4. În ~/vsite/sursa și apoi în ~/vsite/main: `git add -A && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -m "Știre: titlu" && git push`. Nu folosi niciodată push --force. Dacă push-ul e respins, `git pull --rebase` o dată și reîncearcă.
5. După 1–2 minute verifică pagina `https://vestinfo-site.pages.dev/stiri/<slug>.html` cu WebFetch (shell-ul s-ar putea să nu ajungă la pages.dev).
„Pe scurt” NU se pune pe site: informațiile expiră în aceeași zi.
