# Vstupní JSON

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Výsledky](vystup.md)

Nejjednodušší cestou k JSON je [scénář v Markdownu](scenare.md). Příkaz `./alenka preloz examples/scenare/osvc.md` ukáže jeho
překlad. Po sestavení modelu pomocí `./alenka sestav` spustíte hotový JSON příkazem
`model/.lake/build/bin/alenka-model examples/varianty.json`. Přehled příkazů a voleb zobrazíte pomocí
`model/.lake/build/bin/alenka-model --help`. [Vstup jedenácti variant](../examples/varianty.json) · [Celá tabulka](../examples/varianty.txt)

Soubor se skutečnými částkami držte mimo repozitář. V Markdownu i JSON můžete použít
[stejné názvy polí](#české-názvy-v-json). Příkaz `preloz` ve výchozím nastavení vypíše dosavadní názvy.
Tečku v cestě nahrazuje v JSON vnořený objekt. Zápisu `osvc.zivnost = 100 000 Kč` tak uvnitř jedné
varianty odpovídá `"osvc":{"zivnost":100000}`.

[Příklad](#příklad) · [Částky](#částky-a-kontrola-vstupu) · [Výchozí hodnoty](#výchozí-hodnoty) ·
[Dědění](#varianta-ze-základu) · [Korekce](#korekce-podle-formulářů) · [Hranice modelu](hranice-modelu.md)

## České názvy v JSON

První příkaz vypíše vstup, druhý ho rovnou předá modelu. Zkuste v překladu najít `investicniVypis`,
`"nastroj":"kupniOpce"` a `"kontrakty":"podlePlneni"`. Zápis `futures` platí i pro jeden kontrakt.

<!-- overit -->
```bash
./alenka preloz examples/scenare/hotovost.md --ceske-nazvy
./alenka preloz examples/scenare/hotovost.md --ceske-nazvy | model/.lake/build/bin/alenka-model -
```

[Přehled názvů](gramatika/v1.md#názvy-polí-a-voleb) platí i uvnitř objektu vloženého do Markdownu.
JSON vyžaduje dvojité uvozovky u jmen a textů, pro příznaky používejte `true` a `false`.
V témže objektu uveďte jen jeden název pole. Současné zadání `broker` a `investicniVypis` je chyba,
i kdyby měly stejný obsah. Různé varianty nebo různé osoby mohou každá používat jiný zápis.

Výchozí [překlad pro skripty](vystup.md#co-předat-dalšímu-programu) používá dosavadní klíče.
Stálá ID výkladů a cesty k původu v dokladech zůstávají stejná při obou zápisech.

V této variantě označuje `duben` jednu smyšlenou výplatu dividendy. Při opravě srážky stačí v odvozené
variantě změnit `investicniVypis.udalosti.duben.srazka`. Příklad používá vymyšlený stát a kurz.

<!-- overit -->
```json
{"rok": 2026, "varianty": [{
  "nazev": "Duben",
  "zamestnani": 600000,
  "investicniVypis": {
    "metodaKurzu": "jednotny",
    "zaklad": "obecny",
    "udalosti": {"duben": {
      "druh": "dividenda", "den": "2026-04-15", "statZdroje": "A", "mena": "EUR",
      "castka": 2000, "srazka": 300, "kurz": 25, "jednotek": 1,
      "sazbaSmlouvy": 15, "prostyZapocet": true
    }}
  }
}]}
```

## Propojený roční vstup

Z [plánu v Markdownu](scenare.md#propojený-plán) vytvoříte JSON i přímo pro Lean.

```bash
./alenka preloz examples/scenare/dite.md | model/.lake/build/bin/alenka-model propojene -
```

Kořen vyžaduje `druh` s hodnotou `"propojeny"`, `rok`, slovník `subjekty` a neprázdný seznam `varianty`.
Každý subjekt má jedinečné ID jako klíč, hodnotou je objekt `druh` a `nazev`. Každá varianta má `nazev`,
volitelný `zaklad` a `udaje` podle ID. Změny se slučují jako u [běžných variant](#varianta-ze-základu).
Volba `korekce` platí pro celý plán. Volitelný `odhad` používá stejné
[parametry](vstup/roky.md#rok-bez-vyhlášených-parametrů) jako u jednoho poplatníka.
V [řadě let](vstup/roky.md#přenosy-podle-id) má každý rok vlastní seznam subjektů.

<!-- overit: propojene -->
```json
{
  "druh": "propojeny", "rok": 2026,
  "subjekty": {"jan": {"druh": "osoba", "nazev": "Jan"}},
  "varianty": [
    {"nazev": "Mzda", "udaje": {"jan": {"zamestnani": 600000}}},
    {"nazev": "Vyšší mzda", "zaklad": "Mzda", "udaje": {"jan": {"zamestnani": 720000}}}
  ]
}
```

| Druh | Údaje pod ID subjektu |
| --- | --- |
| `osoba` | Pole jediné varianty DPFO bez jména, základu a spolupráce. `pouzeEvidence` dovolí jen evidenci a případné `rodice`. `prohlaseniU` je ID firmy nebo měsíce podle ID. |
| `domacnost` | `clenove` jsou ID osob. Volitelně `clenstvi.<id>`, `spoluprace` a dvojice `manzele`. U `deti.<id>` zadejte `rodice` a `poradi`, případně `ztpp` a `mesice` podle [rodiny](vstup/rodina.md). Pole `uplatnuje` musí přiřadit každý měsíc nároku právě jednou. Vynechat je lze pouze při `"mesice":[]`. |
| `hypoteka` | `domacnost`, seznam `dluznici`, `uroky` v celých Kč, `uplatnuje` jako ID jednoho dlužníka či `"rovnymDilem"`. Pro část roku použijte `urokyMesicu` nebo `mesice`. U [více smluv](propojene-scenare.md#předání-nároku-a-dvě-smlouvy) zadejte `obstaranoDne`, kladné `poradi` a při části roku výslovně `mesice`. |
| `firma` | `starsiZisk` a `vyplataZisku` v Kč nebo více výplat v `rozhodnuti`. Pro DPPO doplňte `vysledekPredMzdou` se znaménkem. `mzda.<id>` je částka, dvojice pro pololetí nebo [12 měsíců](propojene-scenare.md#dva-zaměstnanci). Nula znamená období bez vztahu. |
| `sverenskyFond` | `zakladatel`, seznamy `spravci` a `obmysleni`, při souběhu rolí `jednajiSpolecne`. Dále `ziskKPlneni`, zdroje `majetek.<id>` se `zustatek` a původem `vyclenil`. Každé `plneni.<id>` má `den`, `prijemce` a `castka`. |
| `zahranicniSubjekt` | `rezidence`, `forma`, `role`, `platby` a u fondu `klasifikace` podle [příkladů](fond-a-holding.md#zahraniční-převody). |

Společné odpočty a děti vynechte v osobních polích. Vedle mzdy z propojené firmy nelze osobě zadat jiné zaměstnání,
dalšího zaměstnavatele zapište jako firmu. U `zahranicniDividenda` zadejte `stat`, `prijem`, `dan`, `sazbaSmlouvy` a
přepínač `zahrnout`. Tato zkratka obsadí samostatný základ a zápočet. K automaticky zahrnutým mzdám, podílům a
zahraniční dividendě připojte jen další platby přes `dalsiTok.prijato` a `dalsiTok.zaplaceno`. [Soukromý výpis](propojene-scenare.md#jak-připojit-soukromý-výpis) patří do
`investicniVypis` příslušné osoby. Tok z něj doložte přes `tokZVypisu` a jeho pohyby z `dalsiTok` vynechte.
Při samostatném výpočtu bez těchto vazeb použijte obvyklý celkový `tok`.

U `ucast.<id>` určete `podilNaZisku` a případný `podilNaKapitalu` v procentech nebo zlomkem.
Příjemcem je osoba, firma nebo fond. U posledních dvou doložte pro osvobození také `drzbaOd`
a `podminkyOsvobozeni`. Předčasné uplatnění vyžaduje `uplatnitPredem = true`. Výsledek následné
kontroly uveďte v `drzbaSplnena`, při porušení též `dodatecneSrazeno`.
Na úrovni plátce zadejte společně `rozhodnutoDne` a `vyplacenoDne`, případně zvláštní `rozhodnyDen`
a pro den srážky `zaverkaDne`. Datum má tvar `"2026-08-11"`. U matky vyžaduje výpočet daně
`primeNaklady` k osvobození a volbu `vynosyZahrnuty`. Lze doplnit `prokazanaRezie`.
[Podmínky a příklady](fond-a-holding.md)

Volitelný seznam `pruzkumy` obsahuje objekty `nazev`, `zaklad`, `subjekt`, `cil`, případné `seskupitPodle`
a `volby`. Každá volba má `pole` s cestou od ID a seznam `hodnoty`. Kořenové `pruzkum` vybere název
pro spuštění průzkumu. Propojený vstup ověřuje i samotný příkaz `alenka-model propojene`.
[Průzkum celých variant](scenare.md#průzkum-celých-variant) vlastní zápis v JSON nemá. Hotové kombinace vypíše
`preloz --pruzkum NÁZEV` jako běžné varianty.

## Kde hledat jednotlivá pole

| Oblast | Pole varianty nebo volba | Ukázka |
| --- | --- | --- |
| <a name="zaměstnání-a-dohody"></a>[Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody) | `zamestnani`, `mzdyPoMesicich`, `dpp`, `prace` | [Souběhy](../examples/scenare/prace.md) · [Mzdy](vstup/prijmy.md#měsíční-rozpis-mzdy) · [DPP](vstup/prijmy.md#dohody-o-provedení-práce) · [Slevy na pojistném](vstup/prijmy.md#slevy-na-sociálním-pojistném) · [Riziková práce](vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) |
| <a name="samostatná-činnost"></a>[Samostatná činnost](vstup/prijmy.md#samostatná-činnost) | `osvc`, `najem`, `drivejsiZtraty`, `spoluprace` | [Živnost](../examples/scenare/osvc.md) · [výdaje z nájmu](vstup/prijmy.md#výdaje) |
| <a name="ostatní-příjmy"></a>[Ostatní příjmy](vstup/ostatni.md#ostatní-příjmy) | `ostatni` včetně akcií, podílů, nemovitostí, kryptoaktiv a darů | [Prodej akcií](../examples/scenare/domacnost.md) |
| [Deriváty](vstup/ostatni.md#deriváty) | `ostatni.derivaty` nebo dvě skupiny `ostatni.skupinyDerivatu` s volitelným `volbaVykladu.seskupeni` | [Porovnání výkladů](../examples/scenare/vyklady.md) |
| [Jednotlivé opce a futures](kontrakty.md) | `investicniVypis.kontrakty`, `investicniVypis.nakladyKontraktu`, `investicniVypis.dalsiZbytkove`, `volbaVykladu.kontrakty` | [Výpis](../examples/scenare/kontrakty.md) · [Přelom let](../examples/scenare/premie.md) |
| <a name="odpočty"></a>[Odpočty](vstup/rodina.md#odpočty) | `odpocty` pro dary, úroky a spoření | [Úroky](../examples/scenare/spolecne/hypoteka.md) · [dar](../examples/denik/2026/plan.md) |
| <a name="manžel-a-děti"></a>[Manžel a děti](vstup/rodina.md#manžel-a-děti) | `osobni` a měsíce nároku | [Děti](../examples/scenare/spolecne/rodina.md) |
| <a name="zdravotní-pojistné-osvč"></a>[Zdravotní pojistné OSVČ](vstup/pojistne.md#zdravotní-pojistné-osvč) | `pojistne.zdravotniMinimumMesicu`, `pojistne.zdravotniZalohy` | [Hlavní činnost](../examples/scenare/osvc.md) |
| <a name="důchodové-pojistné-osvč"></a>[Důchodové pojistné OSVČ](vstup/pojistne.md#důchodové-pojistné-osvč) | `pojistne.duchodoveHlavniMesicu`, `pojistne.duchodoveVedlejsiMesicu` a rozpis záloh | [Vedlejší činnost](halere.md) |
| <a name="zdravotní-pojistné-obzp"></a>[Zdravotní pojistné OBZP](vstup/pojistne.md#zdravotní-pojistné-obzp) | `obzp` a měsíce jiného krytí | [Příklad ZP MV](../validation/priklady/zpmv-platby-2027.json) |
| <a name="paušální-režim"></a>[Paušální režim](vstup/pausalni-rezim.md#paušální-režim) | `pausalniRezim` včetně vypořádání | [První pásmo](../examples/scenare/osvc.md#co-kdybych-byl-od-ledna-v-paušálním-režimu) |
| <a name="zaokrouhlení-a-předepsání-daně"></a>[Zaokrouhlení a předepsání daně](vstup/platby.md#zaokrouhlení-a-předepsání-daně) | Daň podle § 16ab a § 38b | [Tabulka DPFO](../examples/varianty.txt) |
| <a name="přiznání-platby-a-peněžní-tok"></a>[Přiznání, platby a peněžní tok](vstup/platby.md#přiznání-platby-a-peněžní-tok) | `priznani`, `platbyDane`, `rocniZuctovani`, `tok` | [Zaplacené zálohy](vystup.md#proč-přeplatek-nesnižuje-roční-daň) · [roční zúčtování](../examples/scenare/zuctovani.md) · [tok](../examples/scenare/osvc.md) |
| <a name="výpočet-přes-více-let"></a>[Výpočet přes více let](vstup/roky.md#výpočet-přes-více-let) | `roky`, `varianta`, `zmeny`, `mesicPrehledu` a `lhutaPriznani` | [Přenos ztráty](../examples/scenare/roky.md) |
| <a name="rok-bez-vyhlášených-parametrů"></a>[Rok bez vyhlášených parametrů](vstup/roky.md#rok-bez-vyhlášených-parametrů) | `odhad` a zpětná zkouška | [Výhled na rok 2028](vstup/roky.md#rok-bez-vyhlášených-parametrů) |
| [Výpis brokera](vstup/prijmy.md#výpis-brokera) | `investicniVypis.udalosti`, `investicniVypis.metodaKurzu`, `investicniVypis.zaklad`, `investicniVypis.potvrzeni`, [`investicniVypis.vsechnyProdeje`](vstup/prijmy.md#spárované-prodeje-akcií) | [Markdown](../examples/scenare/broker.md) · [CSV](../examples/scenare/broker-csv.md) |
| [Kapitál a zahraniční příjmy](vstup/prijmy.md#kapitálové-příjmy) | `kapital`, `samostatnyZaklad`, [`zapocetZahranicniDane`](vstup/prijmy.md#zahraniční-příjmy-a-zápočet) | [Zápůjčky](../examples/scenare/varianty.md) · [zápočet](../validation/formulare/dpfdp7-prilohy.json) |
| [Celé Kč u zápočtu](vstup/prijmy.md#porovnání-celých-korun) | `prijemPresne`, `vydajePresne` a `danPresne` v položce zápočtu nebo nepotvrzený úhrn z výpisu | [Vliv na zápočet a daň](../examples/scenare/zapocet.md) |

<a name="výdaje-a-děti"></a>Podrobnosti k volbě [výdajů](vstup/prijmy.md#výdaje) a [pořadí dětí](vstup/rodina.md#manžel-a-děti)
najdete u příslušných polí.

## Výsledky a další výpočty

[Katalog příkazů](../skills/alenka-dane/references/vypocty.md) uvádí příklady, formáty a omezení.

- <a name="doklad-v-json"></a>[Doklad v JSON](vystup.md#doklad-v-json) · <a name="zpráva-o-variantách"></a>[Zpráva o variantách](nastroje.md#zpráva-o-variantách) ·
  <a name="další-příkazy"></a>[Další příkazy](nastroje.md#další-příkazy)
- <a name="citlivost-varianty"></a>[Citlivost varianty](nastroje.md#citlivost-varianty) ·
  <a name="rezervy-do-zákonných-hranic"></a>[Rezervy do zákonných hranic](nastroje.md#rezervy-do-zákonných-hranic) ·
  <a name="zpětný-výpočet"></a>[Zpětný výpočet](nastroje.md#zpětný-výpočet)
- <a name="průběh-odvodů-přes-rozsah-příjmu"></a>[Průběh odvodů přes rozsah příjmu](nastroje.md#průběh-odvodů-přes-rozsah-příjmu) ·
  <a name="platební-kalendář"></a>[Platební kalendář](nastroje.md#platební-kalendář)
- <a name="měsíční-paušální-záloha"></a>[Měsíční paušální záloha](vstup/pausalni-rezim.md#měsíční-paušální-záloha) ·
  <a name="paušální-režim-na-další-rok"></a>[Paušální režim na další rok](vstup/pausalni-rezim.md#paušální-režim-na-další-rok)
- <a name="prodej-akcií-po-jednotlivých-nákupech"></a>[Prodej akcií po jednotlivých nákupech](plany.md#prodej-akcií-po-jednotlivých-nákupech) ·
  <a name="rozdělení-v-domácnosti"></a>[Rozdělení v domácnosti](plany.md#rozdělení-v-domácnosti)
- [DPPO a vyúčtování firmy](dppo.md) · [DPH z dokladů](dph.md)
- <a name="obrat-pro-registraci-k-dph"></a>[Obrat pro registraci k DPH](plany.md#obrat-pro-registraci-k-dph) ·
  <a name="výplata-ze-sro-a-samostatný-základ-dpfo"></a>[Výplata ze s.r.o.](plany.md#výplata-ze-sro) ·
  <a name="osvč-nebo-sro"></a>[OSVČ, nebo s.r.o.](plany.md#osvč-nebo-sro)

## Příklad

Například `{"rok":2025,"varianty":[{"zamestnani":600000}]}` spočítá roční daň ze mzdy za rok 2025.
Následující příklad používá výchozí rok 2026.

<!-- overit -->
```json
{"varianty": [
  {"nazev": "OSVČ paušál",
   "zamestnani": 0,
   "osvc": {"remeslo": 0, "zivnost": 1500000, "najemObchodni": 0, "jine": 0,
            "vydaje": "pausal", "skutecneVydaje": 1000000},
   "najem": {"prijmy": 0, "vydaje": "pausal", "skutecneVydaje": 0},
   "ostatni": {"cpPrijmy": 0, "cpNaklady": 0, "kryptoPrijmy": 0, "kryptoNaklady": 0,
               "prilezitostne": 0, "prilezitostneNaklady": 0},
   "odpocty": {"dary": 0, "uroky": 0, "urokyMesicu": 12, "sporeni": 0},
   "osobni": {"manzelSDitetemDo3": false, "prijemManzela": 0, "manzelZtpp": false,
              "invalidita": "zadna", "ztpp": false,
              "deti": [false, {"poradi": 3, "ztpp": false}]},
   "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12}}
]}
```

## Částky a kontrola vstupu

Neznámý klíč nebo chybný typ ukončí výpočet chybou s cestou k poli. V přímém ročním JSON má `null`
dva zvláštní významy. V [odvozené variantě](#varianta-ze-základu) odebírá pole ze základu.
Uvnitř seznamu [pracovních vztahů](vstup/prijmy.md#více-vztahů-a-dpč) znamená `"sjednano": null`,
že u pracovního poměru nebo DPČ nebyla sjednána částka. U DPP se pole vynechává.
[Blok `alenka`](scenare.md#jak-se-zapisují-vstupy) hodnotu `null` nepřijímá. Pro odstranění pole použijte `odeber`.

V roční variantě DPFO se částky obvykle zadávají jako nezáporná čísla v celých Kč, například `1000`,
`1000.0` nebo `1e3`. Haléře lze zadat třeba u cenných papírů, převodů v `kryptoCasovyTest`
a částek na [dokladech DPH](dph.md#jeden-doklad). Platný zápis je `100000.01`.
U [výpisu brokera](vstup/prijmy.md#výpis-brokera) se částky zadávají v měně platby spolu s kurzem.
[Výsledek hospodaření firmy](dppo.md#vstup-a-výsledek) může být záporný. Úvodní značku BOM CLI přeskočí.

## Výchozí hodnoty

Kořenový objekt pro DPFO musí mít neprázdný seznam `varianty`. Pole `rok` vybere období pro všechny
varianty. Bez [odhadu](vstup/roky.md#rok-bez-vyhlášených-parametrů) lze zvolit roky 2020 až 2027.
Při vynechání roku se počítá rok 2026. Volitelný text `popis` slouží jako poznámka. V každé variantě
lze vynechat celé skupiny údajů. Pro vynechaná pole platí tyto výchozí hodnoty. Které z nich výstup oznámí, najdete
u [předpokladů výpočtu](scenare.md#co-výpočet-předpokládá).

| Pole | Výchozí hodnota |
| --- | --- |
| `nazev` | `varianta 1`, `varianta 2` atd. Zadaný název musí být neprázdný jednořádkový text. |
| Vynechané volitelné částky a příznaky bez zvláštního pravidla | 0 Kč a `false`, včetně `vybranoSrazkou`. |
| [Prohlášení u zaměstnavatele](vstup/prijmy.md#zaměstnání-a-dohody) | U `mzdyPoMesicich` je výchozí `true`, u samostatné `dpp` je to `false`. U `prace.vztahy` je `prohlaseni` povinné a `slevy` mají výchozí hodnotu `false`. |
| `osvc.vydaje`, `najem.vydaje` | `pausal`. Při volbě `skutecne` je pole `skutecneVydaje` povinné. |
| `kapital.ostatni`, `kapital.urokyPodnikatelskehoUctu` | 0 Kč. První pole zahrnuje ostatní zdanitelné výnosy podle § 8 bez výdajů, druhé jen úrok z účtu určeného bankou k podnikání. |
| `kapital.zapujcky`, `kapital.splaceni`, `kapital.zahranicniPlneni` | Prázdné seznamy. Každá položka uvádí obě částky včetně případné nuly. Zápůjčka nebo úvěr má pole `uroky` a `zaplaceneUroky`, splacený dluhopis nebo vkladní list `vyplaceno` a `nabyvaciCena`, zahraniční penzijní nebo pojistné plnění `vyplaceno` a `snizeni`. |
| `urokyMesicu`, `urokyStareMesicu` | 12 měsíců při kladných úrocích v příslušném režimu, jinak 0. Při kladných úrocích lze zadat 1 až 12 měsíců. |
| `urokyDomacnostMesicu` | Delší z obou období. Při souběhu obou režimů jen po část roku je pole povinné. |
| `cpUhrn`, `kryptoUhrn` | Příjmy zadané v `cpPrijmy`, resp. `kryptoPrijmy`. |
| `urokyPodilPoLimitu` | Celý uznatelný odpočet domácnosti připadá tomuto poplatníkovi. |
| `osobni.invalidita`, `osobni.deti` | `zadna` a prázdný seznam. Další možnosti invalidity jsou `1-2` a `3`. |
| `tok` | Model neurčí, kolik zbude. Při zadání objektu jsou povinná obě pole `prijato` a `zaplaceno`. |
| `pojistne.zdravotniMinimumMesicu` | Počet měsíců (0 až 12) se odvodí z `pojistne.zdravotniZalohy`. Bez obou údajů se zdravotní pojistné OSVČ nepočítá. |
| `pojistne.duchodoveHlavniMesicu`, `pojistne.duchodoveVedlejsiMesicu` | Počet měsíců příslušného druhu započtených pro vyměřovací základ podle § 5b. Při změně během roku zadejte obě pole. Bez obou údajů se v běžné variantě důchodové pojistné nepočítá. |
| `pojistne.duchodoveRozhodneMesicu`, `pojistne.duchodoveHlavniRozhodneMesicu` | Výchozí je počet měsíců příslušného druhu pro § 5b. První pole udává vedlejší měsíce pro rozhodnou částku. Při změně druhu činnosti obě pole určují také poměr pro výpočet příjmu z vedlejší činnosti podle § 10 odst. 2. |
| `pojistne.duchodoveHlavniVykonMesicu`, `pojistne.duchodoveVedlejsiVykonMesicu` | Skutečný počet měsíců výkonu před vyloučením. Pro každý druh použije CLI jako výchozí vyšší z počtů pro § 5b a § 10. Pokud skutečný počet tuto hodnotu převyšuje, zadejte jej zde. Tak lze uvést i druh činnosti, u kterého byly všechny měsíce vyloučeny z obou výpočtů. Součet měsíců výkonu smí být nejvýše 12. |
| `pausalniRezim.zaplaceneZalohy` | Bez objektu se při nesplnění § 7a spočítají roční povinnosti a u vypořádání se zobrazí pomlčka. Při zadání uveďte všechny tři skutečně započtené částky za období (`dan`, `duchodove`, `zdravotni`), i kdyby byly nulové. |
| `pausalniRezim` | Varianta se daní běžně. Objekt `{"pasmo": 1, "mesicu": 12}` uvede zvolené pásmo 1 až 3 a počet měsíců v paušálním režimu 1 až 12, výchozí je 12. Volitelné `oznamenePasmo` (1 až 3) je pásmo z včasného oznámení o jiné výši daně za tento rok. Vynechání znamená, že takové oznámení podáno nebylo. Při nesplnění § 7a se v téže variantě použijí údaje pro běžné přehledy. |

## Varianta ze základu

Varianta může uvést `zaklad` se jménem dřívější varianty a jen pole, která se liší. Objekty se slučují do
hloubky, seznam nahradí původní seznam celý a hodnota `null` pole ze základu odstraní. Název se nedědí.
Varianta bez vlastního pole `nazev` dostane výchozí název podle pořadí.

Při odebrání celého výpisu použijte stejný klíč jako v základu. Pokud se v předcích vyskytl pouze
`broker`, zadejte `"broker": null`. Zápis `"investicniVypis": null` by dřívější čtečka v tomto případě
ignorovala. Dnes dostanete chybu s návodem. Pro zachování dat položku vynechte. U českého základu
fungují pro odebrání obě jména. Stejné pravidlo platí pro `tokBrokera` a `tokZVypisu` u osoby.
V Markdownu můžete vždy použít `odeber investicniVypis` i `odeber broker`.
Zachování dřívějšího významu ve snímcích popisuje
[rozhodnutí 0036](rozhodnuti/0036-2026-12-22-nazvy-scenaru.md#odebrání-v-přímém-json).

<!-- overit -->
```json
{"varianty": [
  {"nazev": "OSVC pausal",
   "osvc": {"zivnost": 1500000, "vydaje": "pausal", "skutecneVydaje": 1000000},
   "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12},
   "tok": {"prijato": 1500000, "zaplaceno": 1000000}},
  {"nazev": "OSVC skutecne", "zaklad": "OSVC pausal", "osvc": {"vydaje": "skutecne"}}
]}
```

Tabulka pak přidá řádky `zaklad varianty`, `rozdil odvodu proti zakladu` a `rozdil toku proti zakladu`. V
příkladu jsou odvody o 31 896 Kč nižší a o stejnou částku víc zbude. Rozdíl toku se vypíše, jen když `tok` zadávají obě
varianty. Výstup `--data` uvádí u varianty `zaklad` a `rozdilProtiZakladu` a v kořenovém klíči `vstup` celý
vstup po rozbalení. Odkaz na neznámou nebo pozdější variantu a název, který má víc dřívějších variant,
skončí chybou s cestou k poli.

Samotné dědění lze spustit příkazem `model/.lake/build/bin/alenka-model rozbal SOUBOR.json`. Přijímá objekt s jediným
polem `varianty` jako v příkladu výše. Potřebuje jedinečné názvy a vrací seznam rozbalených variant.
Překladač tak může vybrat i dokončenou variantu odvozenou z rozpracované. Částky a přípustnost
vstupů ověří až běžný výpočet.

## Korekce podle formulářů

Pole `korekce` v kořeni platí pro všechny varianty i obě osoby při spolupráci. Výchozí `"formulare"` používá
postup pozorovaný v elektronickém přiznání EPO za roky 2020 až 2026. Hodnota `"zadne"` spustí čistý model.
Jiné hodnoty příkaz odmítne.

<!-- overit -->
```json
{"rok":2025,"korekce":"formulare","varianty":[
  {"osvc":{"zivnost":279339},"pojistne":{"duchodoveVedlejsiMesicu":12}}
]}
```

Zadání pochází z [článku o 40 haléřích](halere.md), který porovnává výsledek obou voleb. Záhlaví tabulky uvádí
režim. Před tabulkou najdete podle čísla sloupce provedené korekce i změněné řádky včetně dopadů na pojistné.
Šipka vede od původní hodnoty k nové. Pro rok 2027 i každý odhad platí stejné korekce s upozorněním,
že pro dané období nejsou ověřené. [Rozsah a omezení](hranice-modelu.md#korekce-podle-formulářů)

Volba platí i při přepočtech ve zprávě, citlivosti, rezervách, profilu příjmů, zpětném výpočtu a platebním
kalendáři. Plány domácnosti, prodeje akcií, právní formy a paušálního režimu přijímají stejné kořenové pole
pro své roční výpočty DPFO. V posloupnosti let ho zadejte jednou vedle `roky`. Zpětná zkouška odhadu ho
použije pro obě porovnávané varianty parametrů. Nástroj `find_boundary.py` ověřuje větu čistého modelu
a korekce vždy vypíná.
