# Plány pro dvě návštěvy

[Příklady podle situace](../README.md) · [Zadání a rozhovory s agenty](../../tests/e2e/README.md)

Tyto smyšlené příklady vznikly při zkouškách předání plánu. Každý zachycuje výchozí stav a další otázku.
Otevřete plán v prvním sloupci a zkuste změnit jen některý údaj v nové variantě. Částky jsou v Kč.
[Regresní test](../../tests/test_visits.py) porovnává výpočty obou částí. Značka `<!-- dalsi-navsteva -->`
odděluje části těchto ukázek, u poslední je v [podkladu opcí](24/opce.md).

## Osobní plány

Záporný doplatek znamená přeplatek. U ztráty čtěte postupně roky 2025, 2026 a 2027, u ostatních řádků
dvě varianty téhož roku.

| Scénář | `--ucel` | Původní výsledek | Po doplnění | Co se změnilo |
| --- | --- | ---: | ---: | --- |
| [01 Zakázka](01/plan.md) | `tok` | 692 088 | 769 664 | Po zaplacení nákladů a odvodů zbývá o 77 576 víc. |
| [02 Dary](02/plan.md) | `doplatek` | −2 840 | −5 840 | Přeplatek roste o 3 000. |
| [03 Prodej akcií](03/plan.md) | `dan` | 65 160 | 72 660 | O korunu vyšší nabídka zvyšuje daň o 7 500. |
| [04 Vedlejší živnost](04/plan.md) | `duchodove` | 17 948 | 0 | Po snížení tržby o korunu zaniká účast. |
| [05 Nájem](05/plan.md) | `dan` | 6 960 | 5 160 | Se skutečnými výdaji klesá daň o 1 800. |
| [06 Přenos ztráty](06/plan.md) | `dan` | 59 160 a 59 160 | 69 660 | V posledním roce se uplatní zbývajících 30 000. |
| [07 Úroky z hypotéky](07/plan.md) | `dan` | 31 236 | 29 886 | Potvrzení banky snižuje daň proti odhadu o 1 350. |
| [08 Zvýšení mzdy](08/plan.md) | `tok` | 471 240 | 493 260 | Přidání od července zvýší čistý tok o 22 020. |
| [09 Odhad pro rok 2028](09/plan.md) | `odvody` | 133 632 | 136 632 | Při stejných předpokladech rostou odvody o 3 000. |
| [10 Lednová dohoda](10/plan.md) | `dan-celkem` | 1 500 | 0 | Zahrnutím dohody do přiznání klesne celková daň o 1 500. |

Po sestavení projektu vyzkoušejte v jeho kořeni srovnání včetně srážky mimo přiznání, změnu účasti
na důchodovém pojištění nebo čerpání ztráty.

<!-- overit -->
```bash
./cz-tax diff examples/navstevy/10/plan.md --ucel dan-celkem --strict
./cz-tax diff examples/navstevy/04/plan.md --ucel duchodove --strict
./cz-tax years examples/navstevy/06/plan.md --ucel dan --strict
```

## Rodina, firmy a DPH

Částky jsou v Kč za rok 2026. U Jeřábu srovnáváme poslední rok původní řady s přidaným rokem 2027.
U Simony porovnáváme původní rozhodnutí s nejvyšším dosažitelným tokem v zadané nabídce.

| Veličina a plán | Poprvé | Po doplnění | Co se změnilo |
| --- | ---: | ---: | --- |
| [11 Daň rodičů po bonusech](11/plan.md) | 61 956 | 69 558 | Střídání rodičů zvýší součet o 7 602. |
| [12 Daň manželů se dvěma úvěry](12/plan.md) | 65 910 | 60 720 | Při stejném celkovém odpočtu se daň sníží o 5 190. |
| [13 Čistý příjem společníka](13/plan.md) | 926 176 | 952 600 | Čistý podíl se nezmění. Rozdíl přinese vyšší mzda. |
| [14 Čistá výplata vlastnici holdingu](14/plan.md) | 0 | 153 000 | V druhé variantě rozděluje vlastní starší zisk také mateřská společnost. |
| [15 Čisté plnění synovi z fondu](15/plan.md) | 51 000 | 136 500 | Větší plnění čerpá zisk i část vkladu zakladatelky. |
| [16 Daň české firmy se zahraniční dcerou](16/plan.md) | neurčeno | 113 350 | Podklad ke smyšlené smlouvě umožní spočítat zápočet. |
| [17 Inkaso za službu po slevě](17/plan.md) | 24 200 | 21 780 | Oprava DPH dodavatele patří do května. Březen zůstává stejný. |
| [18 Daň firmy se dvěma zaměstnanci](18/plan.md) | 251 790 | 243 390 | Od července roste mzda jediného zaměstnance. |
| [19 Daň přejmenované firmy](19/plan.md) | 0 | 29 400 | Firma dočerpá ztrátu roku 2025 i po změně názvu. |
| [20 Čistá výplata ze dvou firem](20/plan.md) | 0 | 51 000 | Z devíti možností jsou čtyři přípustné a dvě z nich mají shodnou výplatu. |

### Jak příklady spustit

V kořeni sestaveného projektu zvolte, koho se otázka týká a kterou hodnotu chcete porovnat.
Příklady pracují s místními soubory. Kontrola DPPO Vlny má úmyslně vybranou jen variantu se smlouvou.

```sh
./cz-tax run examples/navstevy/11/plan.md --subjekt rodina --ucel dan --strict
./cz-tax run examples/navstevy/12/plan.md --subjekt rodina --ucel dan --strict
./cz-tax run examples/navstevy/13/plan.md --subjekt radek --ucel tok --strict
./cz-tax run examples/navstevy/14/plan.md --subjekt koruna --subjekt list --subjekt dana --ucel vyplaty --strict
./cz-tax run examples/navstevy/15/plan.md --subjekt tomas --ucel vyplaty --strict
./cz-tax run examples/navstevy/16/plan.md --subjekt vlna --ucel dppo --varianta "Doložená smlouva XY" --strict
./cz-tax dph examples/navstevy/17/plan.md --json
./cz-tax run examples/navstevy/18/plan.md --subjekt kruh --ucel dppo --strict
./cz-tax years examples/navstevy/19/plan.md --subjekt jerab --ucel dppo --strict
./cz-tax run examples/navstevy/20/plan.md --pruzkum "Jen výplaty" --subjekt simona --ucel vyplaty --strict --json
./cz-tax run examples/navstevy/20/plan.md --pruzkum "Výplaty obou firem" --subjekt simona --ucel tok --strict --json
```

### Rodina

**11.** Petr využije zvýhodnění za celý rok. Po rozdělení měsíců se jeho daň zvýší o 7 602 Kč.
Lea má v obou případech nulovou daň a při zadané mzdě jí model nepřizná roční bonus.
[Společný podklad](11/rodina.md) s údaji o rodičích a dceři se nezměnil.

**12.** Uplatnění úroků začíná domem. Na byt ze 170 000 Kč zbývá po omezení 90 000 Kč.
Když se odpočet Ivy přesune na Otu, jeho daň klesne o 6 750 Kč a její vzroste o 1 560 Kč.
V [rozpisu hypoték](../../doc/vystup.md#výsledky-propojeného-plánu) rozlišujte částku nad limitem
a zbytek po rozdělení mezi dlužníky.

### Podíly a platby

**13.** Radkův hrubý podíl je v obou variantách 100 000 Kč. Ostatním společníkům ale připadne
300 000 Kč, nebo 150 000 Kč hrubého. Zvýšení mzdy přidá Radkovi 26 424 Kč čistého
a Papíru zvýší náklady o 48 168 Kč.

**14.** List převede Koruně 360 000 Kč. Jde o platbu uvnitř skupiny. Koruna může zvlášť rozdělit
180 000 Kč z vlastního staršího zisku. Po vyplacení čistého podílu Daně a odvodu srážky 27 000 Kč
se peníze Koruny zvýší o 180 000 Kč. Pro přehled `skupinaFirem` je třeba vybrat obě firmy.

**15.** Září obsahuje jednu platbu. Při navýšení na 150 000 Kč model použije 90 000 Kč zisku
a 60 000 Kč z vkladu zakladatelky. Srážka činí 13 500 Kč a ve fondu zbývá 120 000 Kč z vkladu.
Výsledek závisí na doloženém původu peněz a vztahu příjemce k zakladatelce.

**16.** Inkaso 106 250 Kč lze zjistit i bez smlouvy. Pro daň firmy chybí podklady.
Zkuste z příkazu vynechat `--varianta "Doložená smlouva XY"`. Přísná kontrola ohlásí
`zahranici.chybi`, přestože plán neobsahuje otazník. Po doložení smlouvy se v nové variantě
započte 12 500 Kč ze srážky 18 750 Kč. Stát XY i smluvní podmínky jsou smyšlené.

### Doklady, mzdy a další roky

**17.** [Doklad](17/prodeje.csv) a [platba](17/platby.csv) zůstávají v CSV. Dobropis v druhé variantě
vrací zákazníkovi 2 420 Kč a nemění březnovou DPH 4 200 Kč. V [rozpisu opravy](../../doc/dph.md#opravy)
je u odběratele duben, u dodavatele květen. Částka 420 Kč v přiznání sama o sobě nedokládá vratku od úřadu.

**18.** Karlovi se od července zvýší měsíční mzda o 5 000 Kč. Zůstane mu o 22 020 Kč víc,
Báře dál 347 928 Kč za rok. Celkový náklad firmy stoupne o 40 140 Kč.
Pro oba čisté příjmy použijte u `run` výběr `--subjekt karel --subjekt bara --ucel tok --strict`.

**19.** Ze ztráty 95 000 Kč se uplatní nejdřív 65 000 Kč a potom 30 000 Kč.
Přejmenovaná firma má dál ID `jerab`. Roky 2026 a 2027 [přebírají počáteční stav](../../doc/vstup/roky.md#přenosy-podle-id)
z řady a vyžadují jeho účetní potvrzení. Samostatně lze přepočítat úplný vstup po přenosech.
[Snímek](../../doc/podklady.md#snímek-výpočtu) prvního roku vytváří test dočasně ze [zdroje](19/2025.md).

### Kdy chybí nejlepší varianta

**20.** Obě firmy mají k rozdělení nejvýše po 120 000 Kč. Tabulka ukazuje Simonin čistý podíl
v Kč pro každou kombinaci hrubých výplat všem společníkům.

| Vlna / Nitka | 0 | 60 000 | 180 000 |
| --- | ---: | ---: | ---: |
| 0 | 0 | 25 500 | nepřípustné |
| 60 000 | 25 500 | 51 000 | nepřípustné |
| 180 000 | nepřípustné | nepřípustné | nepřípustné |

Při prvním průzkumu projde kontrola účelu `vyplaty`. Cíl `nejvyssiCistyPrijem` ale potřebuje
`tokPoOdvodech`. V `skupiny` proto zůstane `nejlepsi` prázdné a `duvod` vysvětlí proč.
Simona už v zadání potvrdila, že nemá mzdu ani jiné příjmy. Teprve výslovný zápis `zamestnani = 0 Kč`
ve druhém základu umožní roční výpočet. Právě zde je důležitý rozdíl mezi chybějícím údajem
a [výchozí hodnotou z katalogu](../../doc/gramatika/v1.md).

## Tři firmy a zahraniční fond

V [plánu 21](21/plan.md) přesáhnou tři návrhy cíl 300 000 Kč, všechny se stejnou částkou pro společníka.
Pro volbu mezi nimi je potřeba další kritérium. Zdanění odkupu ETF zůstává otevřené.

| Návrh | Firmy rozdělí celkem | Společníkovi hrubého | Společníkovi po srážce | Ostatním hrubého |
| --- | ---: | ---: | ---: | ---: |
| Bez výplaty | 0 | 0 | 0 | 0 |
| A | 1 200 000 | 360 000 | 306 000 | 840 000 |
| B | 720 000 | 360 000 | 306 000 | 360 000 |
| C | 300 000 | 300 000 | 255 000 | 0 |
| B + C | 420 000 | 360 000 | 306 000 | 60 000 |

## Investice a výplaty

- [22 · Akcie, opce a futures](22/plan.md) ukazují, co lze spočítat, když chybí posouzení derivátů.
- [23 · Společník s výpisem](23/plan.md) opraví srážku jedné dividendy a přidá potvrzené úhrny opcí.
  Původní [výpis](23/vypis.csv) a [poplatky](23/poplatky.csv) se nemění.
- [24 · Dvě skupiny opcí](24/plan.md) porovnávají [výběr firmy při různých výkladech](../../doc/propojene-scenare.md#změní-výklad-výběr-firmy).
