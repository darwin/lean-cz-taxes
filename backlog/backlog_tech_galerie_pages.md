# Interaktivní galerie posledního stabilního vydání na GitHub Pages

[Backlog](../BACKLOG.md) · Technická vylepšení · `backlog_tech_galerie_pages`

V [galerii](../doc/galerie.md) jsou zatím snímky a příkazy. Po prvním [stabilním vydání](../doc/vyvoj.md#příprava-vydání)
si má návštěvník otevřít ukázky přímo v prohlížeči bez instalace Alenky.

- Při zveřejnění vydání sestavit galerii ze značky `vYYYY.R` nejnovějšího stabilního vydání.
  Změny na `main`, vývojové verze, koncepty ani předběžná vydání nesmějí změnit veřejnou galerii.
- Na GitHub Pages vystavit jen rozcestník a zprávy z [vybraných smyšlených příkladů](../tests/fixtures/gallery.py).
  Zachovat číslo vydání a [označení vzorových dat](../doc/rozhodnuti/0070-2026-12-26-galerie.md).
- Ověřit [v Chromu](../doc/overeni.md#kontrola-html-zprávy) odkazy pod cestou projektu, přepínání variant
  a návrat ze všech šesti ukázek. Zkontrolovat, že pozdější spuštění pro starší vydání nepřepíše novější galerii.
- Po prvním úspěšném nasazení přidat do [README](../README.md) a galerie odkaz s označením stabilní verze.
