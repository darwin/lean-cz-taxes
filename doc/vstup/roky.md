# Navazující roky a odhady

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Příklad v Markdownu](../../examples/scenare/roky.md) ·
[Pět let v truhlárně od roku 2023](../../examples/scenare/roky-2023.md) ·
[Ztráta a zálohy v letech 2024 až 2027](../../examples/scenare/roky-2024.md) ·
[Kdy propojit roky](../podklady.md#nový-rok-nebo-pokračování) ·
[Odhad parametrů](../hranice-modelu.md#rok-bez-vyhlášených-parametrů)

[Výpočet přes více let](#výpočet-přes-více-let) · [Rok bez vyhlášených parametrů](#rok-bez-vyhlášených-parametrů)

## Výpočet přes více let

`python3 tools/years.py roky.json` spočítá po sobě jdoucí roky a hodnoty, které jeden rok předává dalšímu,
zapíše do vstupu následujícího roku. Vyzkoušejte následující zadání.

<!-- overit: years -->
```json
{
  "roky": [{"rok": 2025, "varianta": {"osvc": {"zivnost": 500000}}}, {"rok": 2026, "mesicPrehledu": 5, "zmeny": {"osvc": {"zivnost": 530000}}}]
}
```

V Markdownu můžete [převzít jednu variantu](../scenare.md#převzetí-roční-varianty) z ročního dokumentu
nebo snímku. Překlad ji vloží jako `varianta`. Přenosy a přednost ručně zadaných údajů zůstávají stejné.

První rok nese celou variantu ve tvaru ročního výpočtu. Další rok ji uvede znovu, nebo zapíše jen `zmeny`
proti předchozímu roku: objekty se spojují a hodnota `null` pole odebere. Znovu zadejte údaje vázané na jediný rok,
pokud je chcete použít i v dalším roce. Roční úhrny jednorázových příjmů, například `ostatni.cpPrijmy`, naopak odeberte
hodnotou `null`.

[Dílna v letech 2020 až 2027](../../examples/scenare/roky-historie.md) ukazuje návaznost záloh a přenos ztráty.
Při přechodu z roku 2020 vynecháme `povinnePojistne` a tři [počty měsíců úlevy](pojistne.md#březen-až-srpen-2020).
Převzaté `odpocty.uroky` a `odpocty.urokyMesicu` se v roce 2021 označí jako `odpocty.urokyStare`
a `odpocty.urokyStareMesicu`. Úroky z nového úvěru tak mají vlastní limit.

Nedědí se `investicniVypis`, `volbaVykladu`, `ostatni.derivaty`, `osvc.prechod`, `osvc.prvniEvidenceTrzeb`,
`pausalniRezim.oznamenePasmo`, `pausalniRezim.zaplaceneZalohy`, `drivejsiZtraty`, `platbyDane`, `rocniZuctovani`, `tok`,
`prace.potvrzeni`, `prace.vraceno` ani oba rozpisy záloh v `pojistne`. Jen ve svém roce platí také jednotlivé prodeje a
dary, tedy `kapital.splaceni` a v `ostatni` seznamy `akcie`, `podily`, `nemovitosti`, `kryptoPrevody` a `prijateDary`.
Samotný rozpis pracovních vztahů a výjimek se dědí. Při změně v dalším roce nahraďte příslušný seznam. Údaj
`pojistne.zahajeniOsvc` se dědí a model posoudí nárok na snížené minimum pro každý rok zvlášť.

U [kontraktů přes přelom let](../kontrakty.md#přelom-let) zadejte pro `roky` stejnou volbu
`volbaVykladu.kontrakty` v každém dotčeném roce. Pro `vyklady` ji můžete vynechat.
[Dvě skupiny derivátů](ostatni.md#porovnání-dvou-skupin) lze zadat jen v samostatném ročním výpočtu.

Mezi roky nástroj přenáší:

- nevyužitou ztrátu a zůstatky dřívějších ztrát do `drivejsiZtraty` v celých Kč (§ 34 odst. 1), pětiletá lhůta běží i v
  roce s daní rovnou paušální dani, kdy se ze ztráty nic nečerpá,
- zálohy na daň podle § 38a do `platbyDane.ostatniDanoveZalohy` roku splatnosti podle stejného kalendáře. U každého
  záznamu v `roky` lze zadat `lhutaPriznani` za daný rok v měsících (3, 4 nebo 6, výchozí 3). Zálohy z daně před
  začátkem řady nástroj nezná, ručně zadaná částka za rok má přednost,
- dílčí základ § 7 a zdravotní vyměřovací základ do `prehled` obou rozpisů záloh spolu s prosincovou zálohou jako
  `dosavadniZaloha`, je-li u roku uveden `mesicPrehledu`. Nemá-li předchozí rok rozpis zdravotních záloh, zadejte
  `pojistne.zdravotniZalohy.dosavadniZaloha` ve `zmeny`.

Počet měsíců výkonu pro důchodové zálohy přebírá nástroj z `platby.duchodoveMesicuVykonu` v ročním výpočtu. Sčítá se
hlavní i vedlejší činnost včetně měsíců vyloučených pro roční minimum. Pro zdravotní zálohy má přednost seznam
`pojistne.zdravotniZalohy.cinnost`. Bez obou údajů počítá nástroj s činností po celý rok a uvede to. V roce s paušálním
režimem se běžné zálohy podle § 38a do plateb automaticky nepřidají. Při nesplnění podmínek uveďte skutečné úhrady
včetně případných `ostatniDanoveZalohy` v `pausalniRezim.zaplaceneZalohy`. Při vstupu do režimu nástroj připomene
[úpravu základu předchozího roku](prijmy.md#změna-způsobu-uplatnění-výdajů), dokud v něm nezadáte `osvc.prechod`.

### Výstup a přednost vlastních údajů

Hodnotu zadanou ve vstupu roku nástroj nepřepíše a uvede to. Při zadání `zamestnani`, `mzdyPoMesicich`,
`dpp` nebo `prace` bez objektu `platbyDane` nepřenese zálohy na daň, protože nezná sražené zálohy.
Ověřenou nulu zapište jako `"platbyDane": {"srazeneZalohy": 0}`.
Výstup obsahuje tabulku po letech se součtem za období, u každé
přenesené hodnoty rok původu a zdrojový řádek a v `--json` také úplný vstup každého roku.

Z každého ročního vstupu lze zopakovat samostatný výpočet. Pro dřívější ztráty čtěte v `roky[].ztraty` rok vzniku,
skutečné `uplatneno` a zůstatek `proDalsiRok`. Vstupní `uplatnit` je požadovaná částka. V [příkladu s vedlejší činností](../../examples/scenare/roky.md)
se liší od skutečného odpočtu. Při mzdě 600 000 Kč a ztrátě ze samostatné činnosti 80 000 Kč v roce 2025 se v roce 2026
se základem § 7 ve výši 50 000 Kč uplatní 50 000 Kč a 30 000 Kč zbude.

### Přesun mezi roky

Volba `--presun osvc.zivnost 100000 --z-roku 2025` přesune částku pole z uvedeného roku do následujícího a
vypíše změnu odvodů v obou letech i celkem. Bez `--z-roku` přesouvá z prvního roku.
[Předpoklady](../hranice-modelu.md#roční-daň-a-peněžní-tok)

## Přenosy podle ID

Pro [propojenou řadu](../scenare.md#propojená-řada-let) použijte `./alenka roky`. V překladu má řada
`druh = "propojeny"` a každá položka `roky` nese `varianta` s poli `nazev`, `subjekty` a `udaje`.
[Přenosy](../../tools/linked_years.py) se týkají sousedních roků. Pokud subjekt v jednom roce chybí,
návaznost skončí a v `poznamky` najdete upozornění. Při jeho návratu zadejte počáteční stav znovu.

V [plánu firmy Jeřáb od Astry](../../examples/rozhovory.md#0019--tři-roky-jedné-firmy) se pro rok 2026 přenese
`starsiZisk` z roku 2025. Samostatnému vstupu roku 2026 by tato povinná hodnota chyběla.
Takový plán kontrolujte přes `over` a `roky` nad celou řadou. Pro samostatný výpočet použijte
úplný vstup po přenosech z `roky[].vstup` s `model/.lake/build/bin/alenka-model propojene SOUBOR.json`.
Pouhé doplnění staršího zisku do ročního souboru by ještě nezohlednilo dřívější daňovou ztrátu.

- **Osoba** přebírá ztráty, předpokládané zálohy na daň a podklady pro přehledy jako u jednoho
  poplatníka. Měsíc přehledu a lhůta platí pro osobní výpočty daného roku. Skutečné zálohy mají přednost.
- **Firma nebo český fond** s vlastním výpočtem DPPO může zadat `dppo.stanovenaZtrata`.
  Přenáší se použitelný zůstatek po uplatnění a poslední známá daň pro výpočet záloh.
  V ročním výsledku ukazuje `firmy.<id>.evidenceZtrat.drivejsi` skutečně čerpanou částku `uplatneno`
  a zbývající částku `dalsi` za každé původní období. Při změně podmínek uplatnění zadejte vlastní
  `dppo.ztraty`. Předpis splátky sám úhradu nedokládá.
  Skutečné úhrady patří do `dppo.zalohy` podle [vypořádání DPPO](../dppo.md).
- **Starší zisk firmy** vychází z `nerozdeleno` po rozhodnutí, **zisk fondu** ze `zbyvaZisk`.
  Nový roční výsledek se automaticky nepřičítá. Ostatní majetek fondu pokračuje po zdrojích
  `majetek.<id>.zustatek`. Chybí-li známý konečný stav, doložte novou počáteční hodnotu.
- **[Úrazové pojištění](../propojene-scenare.md#úrazové-pojištění-zaměstnanců) firmy** za I. čtvrtletí převezme základ za poslední čtvrtletí předchozího
  roku. Pokud firma tehdy nikoho nezaměstnávala, počítá se jako nový zaměstnavatel. Vlastní údaj má přednost.
- **[Povinný příspěvek na spoření](prijmy.md#riziková-práce-a-příspěvek-na-spoření)** za prosinec přejde do `zaProsinec`
  u téhož plátce, protože se platí až v lednu. Stejně to funguje v řadě jednoho poplatníka.
- **Rozhodnutí o rozdělení** si do výplaty zachová příjemce i částky. Při vlastním zápisu stejného
  rozhodnutí musí zbývající platby souhlasit. Už vyplacený podíl může mít
  [otevřenou kontrolu držby](../fond-a-holding.md#kontrola-v-dalším-roce).

U každého `prenosy[]` se uvádí subjekt, cesta k poli, hodnota, důvod a rok původu.
`automaticky` označuje výpočet, `zadano` vlastní vstup a `kPotvrzeni` stav k ověření.
Stav potvrzený v účetnictví označte u částky datem `potvrzeno RRRR-MM-DD`. Ve výstupu pak uvidíte
`potvrzeno` a můžete porovnat `predchozi` stav s novou hodnotou. Za správnost podkladů odpovídá uživatel.

## Rok bez vyhlášených parametrů

Rok, pro který ještě nevyšlo nařízení vlády o průměrné mzdě ani sdělení o minimální mzdě, spočítá roční
výpočet s polem `odhad`.

<!-- overit -->
```json
{
  "rok": 2028,
  "odhad": {"rustPrumerneMzdy": 5, "rustMinimalniMzdy": 10},
  "varianty": [{"zamestnani": 600000}]
}
```

Výpočet použije pravidla posledního zavedeného období (2027), jiné období určí `pravidlaRoku`.

Každou mzdu zadejte buď ročním růstem v procentech (`rustPrumerneMzdy`,
`rustMinimalniMzdy`), nebo přímo částkou (`prumernaMzda`, `minimalniMzda`). Růst se skládá po letech od
vyhlášené hodnoty. Průměrná mzda se zaokrouhlí na celé Kč nahoru, takže 48 967 Kč období 2026 při 5 % dá za dva
roky 53 987 Kč. Minimální mzda se zaokrouhlí na celé stokoruny nahoru, stejně jako při vyhlášení (§ 111 odst. 3
zákoníku práce).

Rozhodný příjem dohody o provedení práce se odvodí jako čtvrtina průměrné mzdy zaokrouhlená na pětisetkoruny
dolů. Při pravidlech let 2020 až 2024 zůstává hranice pevná i při jiné mzdě. V obou případech ji lze
změnit polem `rozhodnyPrijemDohody`.

S průměrnou mzdou roste i rozhodná částka pro účast OSVČ s vedlejší činností na důchodovém pojištění.

Tabulka začíná řádkem `ODHAD` s použitým předpokladem. Výstup `--data` i doklad `--json` nesou objekt
`odhad` s rokem pravidel a všemi třemi částkami. Doklad cituje pravidla zvoleného období, vynechá citace
vyhlášených hodnot, které předpoklad nahradil, a vyjmenuje je v `odhad.nahrazeneDeklarace`.

Odhad s nulovým růstem má stejné parametry jako poslední vyhlášený rok. Víceletý výpočet přijme `odhad` u
kteréhokoli roku a označí ho jako odhad. V terminálu `alenka roky` označí i součet s odhadem.

[Předpoklady](../hranice-modelu.md#rok-bez-vyhlášených-parametrů) · [Zpětná zkouška odhadu](../nastroje.md#zpětná-zkouška-odhadu)
