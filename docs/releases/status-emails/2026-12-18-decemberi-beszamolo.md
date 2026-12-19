# 2026-12-18 — Decemberi beszámoló (biztonság, lokális modell, élő demó, kézirat)

- Címzett: Dr. Bilicki Vilmos (válasz a 2026-12-09-i levélre)
- Tag: – (commit, a #60 beolvasztása: `0de369991b0093723a139d06390769ab5751d404`)
- Státusz: elküldve (2026-12-16); a küldött levélben a szerző a Gmail jelzései alapján apró nyelvtani javításokat tett és beírta a Neptun-kódot, a szöveg egyébként változatlan

---

**Tárgy:** Szakdolgozat I. - Varga Bence Tamás - <Neptun-kód> - Decemberi beszámoló (december 7–18.)

**Tisztelt Dr. Bilicki Vilmos!**  
Köszönöm a december 9-i visszajelzését és az M2 lezárását. A levelében kért december 18. körüli beszámolót küldöm: a biztonsági javításokról, a lokális modell méréséről, az élő demóról és a kézirat vázáról, valamint a PostgreSQL-es tesztkör újrafuttatásáról.

**Elkészült**
- Biztonsági kör (december 7–13.): a sikertelen bejelentkezések korlátozása azonosítónként és címenként, 15 perces ablakban; a korlát elérése után a szerver a jelszó ellenőrzése előtt 429-es választ ad Retry-After fejléccel, magyar hibaüzenettel (ADR 0014, tests/test_sign_in_limits.py). Az élő próbán öt hibás kísérlet után jött a 429, egy másik tag közben be tudott lépni.
- Az Android API-token titkosítva tárolódik (AES-256-GCM, Android Keystore kulcs alatt); a korábbi verzióból maradt sima tokent az első olvasáskor titkosítja. Az emulátoros végponttól végpontig próba minden esete sikeres, a beállításokban már csak a titkosított token van.
- Egyéni vállalkozói nevek maszkolása a kimenő modellhívás előtt: a lehetőségeket összevetettem, és mindig bekapcsolt, determinisztikus maszkolást építettem (ADR 0015, tests/test_masking.py); a 200 mért rekordból 3 változik.
- Lokális modell mérése ugyanazon a 200 elemes kiértékelőn, három kis modellel a saját laptopomon (Ollama, OpenAI-kompatibilis felület), ugyanazzal a szótárral, prompttal, öt mintával és küszöbszabállyal, a küszöböt csak a fejlesztői részhalmazon választva. A teszt részhalmazon:
  - felhős modell: 79,8% lefedettség, a lezártak 93,7%-a helyes (5 hibás lezárás), medián 0,98 s hívásonként, a futás 0,034 USD; a 200 rekordból 78-nak a kereskedőneve, leírása és összege kerül ki a gépről;
  - gemma4:e2b: 88,9% lefedettség, 80,7% pontosság (17 hibás), medián 0,10 s;
  - gemma3:4b: 81,8% lefedettség, 84,0% pontosság (13 hibás), medián 0,27 s;
  - ministral-3:3b: 64,6% lefedettség, 100,0% pontosság (0 hibás), medián 0,17 s;
  - a lokális futásoknál semmi nem hagyja el a gépet, API-költség nincs.
- A mérés tanulsága: pontosságban egyik lokális modell sem éri el a felhőst. A két Gemma-modell több tételt zár le, de rosszul, és a hibáik többsége ugyanaz a fajta, mint a felhős modell öt hibája: vegyes kínálatú szupermarket, amelynek kártyás szövegében nincs kosárinformáció. Ez az Ön december 1-jei megállapítását erősíti: erre nem az erősebb modell a válasz. A ministral-3:3b biztonságos (nincs hibás lezárás), de alig fed le többet a szótárnál. A betöltött lokális modell hívásonként 4–10-szer gyorsabb a felhősnél.
- Élő demó a böngészőben a szintetikus adatokkal: https://finsync-nv5v.onrender.com. Belépés: anna (admin) vagy balint (tag), jelszó: finsync-demo-2026; a belépési oldalon gombok töltik ki. A demó minden induláskor és minden éjjel 3 órakor visszaáll a kiinduló állapotra, előadás előtt kézzel is újraindítható (ADR 0016, docs/guides/live-demo.md). A modell az élő demóban ki van kapcsolva.
- PostgreSQL-tesztkör a biztonsági módosítások után: friss környezetben a teljes Python-tesztcsomag SQLite-on és PostgreSQL 16-on is lefutott (307 teszt, mind sikeres; PostgreSQL-en 12 csak SQLite-ra érvényes teszt kihagyva). Az első PostgreSQL-futáson az élő demó két újratöltő tesztje hibázott, mert az SQLite-fájlt törli; mivel a demó szándékosan SQLite-on fut, ezt a két tesztet is a csak SQLite-os tesztek közé soroltam. A tárolási kód nem változott.
- A december 9-i levél UX-pontjai: mobilon (768 px alatt) alsó navigációs sáv „Több” menüvel, a fejlécben a tag és a csoport tömör jelzése; a Beállítások öt blokkja összecsukható; az Áttekintésből egy kattintással a hónapra és kategóriára vagy tagra szűrt eseménylistára jut a felhasználó. Új képernyőképek: docs/design/ui/.
- A magyar kézirat váza (v0.4): Bevezetés és az 1–3. fejezet szövegvázlata, a teljes fejezetváz végén a zárófejezet (Összefoglalás, Tapasztalatok, Továbbfejlesztési lehetőségek) kidolgozott vázlatával. A kérésének megfelelően a működés mellett az érvelésre tettem a hangsúlyt: miért a fejlesztői részhalmazon választott küszöbök, miért nem elég az erősebb modell a vegyes szupermarketekhez, és hogyan alakultak ki a saját skillek a valós használatból. Az 1.2-be összevető táblázat került a meglévő megoldásokról (OTP, K&H, Revolut, YNAB, Wallet, Splitwise, közös táblázat). A formát az Informatikai Intézet szakdolgozati szabályzatához igazítottam. A vázat mellékelem.

**Hogyan ellenőrizhető**
- python -m unittest discover -s tests: 307 teszt, mind sikeres; PostgreSQL-en python tests/run_on_postgres.py <adatbázis-URL> (tests/README.md).
- A lokális mérés összevetése: docs/evaluation/local-model-runbook.md (10. szakasz), a négy eredményfájl a docs/evaluation/results/ mappában (2026-11-24 a felhős, 2026-12-12 a három lokális modell); a gyorsítótárból újra előállíthatók.
- Az élő demó a fenti címen; ha 15 percig nincs látogató, elalszik, az első megnyitás kb. egy percig tart.

**Eltérések a tervtől, kockázatok**
- Az Android-alkalmazásban a mindennapi beállítások és a fejlesztői napló szétválasztása, valamint az ismert vegyes láncok automatikus tételsoros bontás felé terelése még nem készült el; a funkciófagyasztás utánra vagy a Szakdolgozat II.-re terveztem, továbbfejlesztési pontként a kéziratban is szerepel.
- Az élő demó a Render ingyenes csomagján fut; az elalvás miatt az első betöltés lassú, és az egyszerre belépők ugyanazt a csoportot látják a következő visszaállításig.
- A lokális mérés egyetlen gépen (RTX 3050-es laptop) készült; a késleltetési számok erre a gépre érvényesek.

**Következő lépések** (január 15., M3)
- A kézirat 1–3. fejezetének átírása saját szavaimmal, a mérési eredmények beépítése a kiértékelő fejezetbe, majd az M3 előzetes zárócsomag (futtatható rendszer, teszt- és mérési eredmények, ismert korlátok, Szakdolgozat II. terv).
- December 7. óta kb. 5,9 órát dolgoztam a projekten; a részletes időnapló: docs/planning/time-log.md.
- A repository: https://github.com/h270445/FinSync (commit: https://github.com/h270445/FinSync/commit/0de369991b0093723a139d06390769ab5751d404)

**Üdvözlettel:**  
**Varga Bence Tamás**  
<Neptun-kód>  
Gazdaságinformatikus nappali hallgató
