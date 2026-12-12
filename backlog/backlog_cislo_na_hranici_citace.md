# [backlog_cislo_na_hranici_citace] Neúplná čísla v citacích zákonných konstant

- [Kontrola částek](../tools/check_quotes.py#L35-L64) čte čísla až z vyříznutého textu. Při hledání citace v ustanovení stačí shoda podřetězce. Částka `600 000 Kč` proto projde jako samostatná hodnota uvnitř `1 600 000 Kč` v § 7 odst. 7 písm. a) ZDP.
- Ve výstupu `lake exe lawQuotes` změnit v paměti `values["CzLaw.Zdp.Dpfo.flatCraftCap"][0]["amount"]` na řetězec `"600000"` a u citace této deklarace zkrátit `text` na `600 000 Kč`. Podstrčit upravený JSON funkci `check_quotes.main` přes `unittest.mock.patch` pro `subprocess.check_output`. Kontrola dál hlásí úspěch u všech 639 citací a 109 hodnot. Původní konstanta v repozitáři má správnou hodnotu.
- Přijmout číselnou oporu jen tehdy, když úryvek dokládá celé číslo v normalizovaném textu příslušného uzlu. Při více výskytech rozlišit skutečně samostatný výskyt. Stejnou podmínku uplatnit i pro historická znění.
- Do [testů kontroly citací](../tools/test_check_quotes.py) přidat částku s oddělenými tisíci, `5 %` uvnitř `15 %`, desetinnou čárku, znaménko a platný výskyt vedle delšího čísla. Upravený příklad musí selhat a nezměněný korpus projít.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední.
