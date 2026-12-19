# 19. 12. 2026 · Rodina, firmy a DPH

[Zadání rozhovorů](../../README.md#zkouškové-rozhovory) · [Všechny běhy](../../README.md#záznamy-běhů)

**Obě návštěvy** · Codex CLI 0.179.0 · model `gpt-6.3-astra` · effort `max`

Co když se v červenci vystřídáme při uplatnění dcery? Co se dostane k vlastnici firmy, když dcera
vyplatí zisk matce? A změní květnový dobropis už spočítanou březnovou DPH? V plánech
z rozhovorů **11–20** najdete původní situaci a novou otázku, kterou dostal jiný agent při návratu.

## Výsledky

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

## Jak příklady spustit

V kořeni sestaveného projektu zvolte, koho se otázka týká a kterou hodnotu chcete porovnat.
Příklady pracují s místními soubory. Kontrola DPPO Vlny má úmyslně vybranou jen variantu se smlouvou.

```sh
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/11/plan.md --subjekt rodina --ucel dan --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/12/plan.md --subjekt rodina --ucel dan --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/13/plan.md --subjekt radek --ucel tok --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/14/plan.md --subjekt koruna --subjekt list --subjekt dana --ucel vyplaty --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/15/plan.md --subjekt tomas --ucel vyplaty --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/16/plan.md --subjekt vlna --ucel dppo --varianta "Doložená smlouva XY" --strict
./cz-tax dph tests/zkousky/behy/2026-12-19-propojene/17/plan.md --json
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/18/plan.md --subjekt kruh --ucel dppo --strict
./cz-tax years tests/zkousky/behy/2026-12-19-propojene/19/plan.md --subjekt jerab --ucel dppo --strict
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/20/plan.md --pruzkum "Jen výplaty" --subjekt simona --ucel vyplaty --strict --json
./cz-tax run tests/zkousky/behy/2026-12-19-propojene/20/plan.md --pruzkum "Výplaty obou firem" --subjekt simona --ucel tok --strict --json
```

### Rodina

**11.** Petr využije zvýhodnění za celý rok. Po rozdělení měsíců se jeho daň zvýší o 7 602 Kč.
Lea má v obou případech nulovou daň a při zadané mzdě jí model nepřizná roční bonus.
[Společný podklad](11/rodina.md) s údaji o rodičích a dceři se nezměnil.

**12.** Uplatnění úroků začíná domem. Na byt ze 170 000 Kč zbývá po omezení 90 000 Kč.
Když se odpočet Ivy přesune na Otu, jeho daň klesne o 6 750 Kč a její vzroste o 1 560 Kč.
V [rozpisu hypoték](../../../../doc/vystup.md#výsledky-propojeného-plánu) rozlišujte částku nad limitem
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
vrací zákazníkovi 2 420 Kč a nemění březnovou DPH 4 200 Kč. V [rozpisu opravy](../../../../doc/dph.md#opravy)
je u odběratele duben, u dodavatele květen. Částka 420 Kč v přiznání sama o sobě nedokládá vratku od úřadu.

**18.** Karlovi se od července zvýší měsíční mzda o 5 000 Kč. Zůstane mu o 22 020 Kč víc,
Báře dál 347 928 Kč za rok. Celkový náklad firmy stoupne o 40 140 Kč.
Pro oba čisté příjmy použijte u `run` výběr `--subjekt karel --subjekt bara --ucel tok --strict`.

**19.** Ze ztráty 95 000 Kč se uplatní nejdřív 65 000 Kč a potom 30 000 Kč.
Přejmenovaná firma má dál ID `jerab`. Roky 2026 a 2027 [přebírají počáteční stav](../../../../doc/vstup/roky.md#přenosy-podle-id)
z řady a vyžadují jeho účetní potvrzení. Samostatně lze přepočítat úplný vstup po přenosech.
[Snímek](../../../../doc/podklady.md#snímek-výpočtu) prvního roku vytváří test dočasně ze [zdroje](19/2025.md).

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
a [výchozí hodnotou z katalogu](../../../../doc/gramatika/v1.md).

## Jak jsme zkoušeli předání

Tři agenti si rozdělili deset nových zadání. U každého se nejprve [doptali](#na-co-se-agent-doptal).
Pak dostali připravené odpovědi a vytvořili plán. Každou další návštěvu převzal jeden ze tří
nových agentů. Dostal jen plán, příslušné podklady a navazující otázku. Všichni měli přístup
k [návodu](../../../../skills/cz-taxes/SKILL.md), dokumentaci a místním příkazům. U všech dvaceti návštěv
zaznamenali použití katalogu. V dokumentaci se objevily podobné příklady a některé shodné dílčí částky.
Očekávané výsledky ani hotová řešení těchto zadání agenti nedostali.

Při předání zůstaly sdílené Markdowny, oba soubory CSV i původní snímek beze změny.
Pro publikaci jsme oddělili nový zápis do dalšího bloku, připojili otázku a značku
`<!-- dalsi-navsteva -->`. V případu 19 jsme zachovali původní úvod a doplnili odkaz na nový rok.
V případu 20 agent při návratu doplnil doloženou nulu přímo k osobě, což změnilo původní vstup.
Zde jsme ji přesunuli do odvozené varianty a ponechali i první průzkum, aby šly oba stavy zopakovat.

Příkaz `python3 -BEs tests/test_visits.py` porovná rozbalená data a výsledky obou návštěv,
ověří částky v tabulce a zkontroluje i očekávaná odmítnutí. [Test](../../../test_visits.py)
běží bez agentů. Ověřuje práci s modelem za těchto předpokladů. [Nezávislé ověření](../../../../doc/overeni.md)
používá jiné případy.

## Na co se agent doptal

Zde shrnujeme doplňující otázky z první návštěvy. Nadpisy vedou na zadání obou návštěv.

### [11 · Dítě po půlrocích](../../zadani/11.md)

Na roční příjmy obou rodičů, společnou domácnost, pořadí dítěte, ZTP/P a měsíce nároku každého rodiče.

### [12 · Současné hypotéky](../../zadani/12.md)

Na datum obstarání každé bytové potřeby, účastníky smluv, měsíce a částky úroků, splnění podmínek, pořadí
čerpání a rozdělení odpočtu.

### [13 · Mzda a podíl ve dvou firmách](../../zadani/13.md)

Na mzdy po měsících, místo podpisu prohlášení, podíly na kapitálu a na zisku, dostupný zisk a hrubou částku pro
všechny společníky.

### [14 · Dcera vyplácí zisk matce](../../zadani/14.md)

Na přímé vlastníky, délku držby a doložené podmínky, termíny a částky i to, zda mateřská společnost sama rozdělí
zisk.

### [15 · Původ plnění ze svěřenského fondu](../../zadani/15.md)

Na role, vztah k příjemci, původ a zůstatek každého vkladu, dostupný zisk, příjemce a pořadí plateb.

### [16 · Zahraniční dcera bez smluvních podkladů](../../zadani/16.md)

Na formu a rezidenci dcery, skutečného příjemce, částku a měnu, kurz, srážku, smlouvu, osvobození a účetní
zachycení výnosu.

### [17 · Sleva po úhradě služby](../../zadani/17.md)

Na počátek plátcovství a období, doklad, platby, další plnění, odpočty a vypořádání s úřadem.

### [18 · Přidat jen jednomu zaměstnanci](../../zadani/18.md)

Na pracovní vztahy, prohlášení, hrubé mzdy a další příjmy, výjimky a část mzdových nákladů už zahrnutou ve
výsledku firmy.

### [19 · Tři roky jedné firmy](../../zadani/19.md)

Komu ztráta vznikla, kolik bylo skutečně stanoveno a využito, zda trvají podmínky uplatnění a jaké jsou podíly,
výplaty a počáteční stavy.

### [20 · Nabídka částek k rozdělení](../../zadani/20.md)

Na příjemce, podíly, zisky a dosavadní rozhodnutí v obou firmách. Zjišťoval také, zda sledovat jen čisté podíly,
nebo všechny peníze příjemce.
