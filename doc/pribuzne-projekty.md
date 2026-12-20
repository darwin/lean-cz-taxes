# Příbuzné projekty

[Dokumentace](README.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md) · [Návrhy zákonů](aviza.md)

**České daně a pojistné v Leanu počítá také [Lexifina](lexifina.md).** Další tři české projekty v Leanu
prověřují odkazy mezi předpisy z e-Sbírky. Mzdy a souběhy dohod lze srovnat i s českým modelem
[OpenFisca](https://github.com/vlki/openfisca-czechia) v Pythonu.

Pro srovnání s úředními formuláři jsou nám nejblíž kanadský [lean-payroll-ca](https://github.com/amacgregor/lean-payroll-ca)
a americký [ustax](https://github.com/arniber21/ustax). Obdobu [našich 40 haléřů](halere.md) má [OpenReturn](https://github.com/captaincole/OpenReturn).
V jeho modelu rozhoduje zaokrouhlení jediného řádku o rozdílu 62 dolarů.

[České předpisy](#české-předpisy-v-leanu) · [Formuláře](#formuláře-a-zaokrouhlování) ·
[Daně a dávky](#daně-a-dávky-v-leanu) · [Změny pravidel](#změny-pravidel-a-různé-výklady) ·
[Další odvětví](#odkazy-judikatura-a-další-právní-odvětví-v-leanu) ·
[Další jazyky](#další-jazyky-a-spustitelná-pravidla) · [Zdroje rešerše](#jak-jsme-hledali)

## Co přibylo od 11. prosince 2026

Tabulka uvádí vybrané repozitáře založené na GitHubu po první rešerši. Poslední sloupec odkazuje na úspěšné
kontroly v GitHub Actions pro stejnou revizi jako ukázky níže. Přehled dál zahrnuje i starší projekty.

| Založeno | Projekt | Co lze v kódu ověřit | Veřejná kontrola |
| --- | --- | --- | --- |
| 12. 12. | [leanita](https://github.com/allthingssecurity/leanita) | Který výklad nového indického zákona zachovává původní výpočet. | Běh nenalezen |
| 12. 12. | [canadian-tax-lean](https://github.com/evengrey/canadian-tax-lean) | Jak velká je odchylka dvou řádků formuláře od přesného výpočtu dávky. | [Lean a zdrojové XML](https://github.com/evengrey/canadian-tax-lean/actions/runs/50272885654) |
| 12. 12. | [lean-echr](https://github.com/mfurkanakinci/lean-echr) | Kdy posouzení zásahu do svobody projevu zůstane otevřené. | [Lean včetně chybných tvrzení](https://github.com/mfurkanakinci/lean-echr/actions/runs/50364267661) |
| 13. 12. | [law-semantic-diff](https://github.com/serithemage/law-semantic-diff) | Komu po změně věkové hranice vznikne nebo zanikne oprávnění. | [Dopad novel, Catala přeskočena](https://github.com/serithemage/law-semantic-diff/actions/runs/50405431128) |
| 13. 12. | [filing-scrutiny-formalisation](https://github.com/yogkshem-technology/filing-scrutiny-formalisation) | Kdy předat soudní podání k ruční kontrole. | [Lean a Catala](https://github.com/yogkshem-technology/filing-scrutiny-formalisation/actions/runs/49745305022) |
| 17. 12. | [lean-payroll-ca](https://github.com/amacgregor/lean-payroll-ca) | Která odchylka úřední kalkulačky změní výplatu. | [Lean a testovací data](https://github.com/amacgregor/lean-payroll-ca/actions/runs/50375934719) |
| 17. 12. | [taxlean](https://github.com/akhil-619/taxlean) | Zda při nižším odpočtu vyjde starý režim vždy dráž. | [Sestavení a audit](https://github.com/akhil-619/taxlean/actions/runs/50082756380) |
| 17. 12. | [coerent-lean](https://github.com/coerent-ro/coerent-lean) | Kdy vyšší hrubá dividenda sníží částku, která společníkovi zbude. | [Lean, katalog a vstupy](https://github.com/coerent-ro/coerent-lean/actions/runs/50029823666) |

## České předpisy v Leanu

### [lean-tax-models](https://github.com/lexifina/lean-tax-models) — české daně a pojistné OSVČ

Česká část modelu Lexifina ukazuje, co v roce 2025 udělá jediná koruna navíc na hranici paušálního pásma
nebo při vzniku účasti vedlejší OSVČ na důchodovém pojištění. Při srovnání záleží i na znění předpisu.
Modul pro rok 2026 při členění pojistného vynechává případy, kdy 55 % zisku nedosáhne minima podle lednového
znění. Doprovodný projekt zpřístupňuje i výpočet kalkulačky Ministerstva financí pro rok 2025.
[Hraniční případy v Leanu](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzTax/Walls.lean#L38-L51) ·
[Rozsah modulu pro rok 2026](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/SelfSocial.lean) ·
[Kalkulačka MF pro rok 2025](https://github.com/lexifina/tax-calculator-search/blob/f9f7c9d3f7616e1d65da563315c7850f5b40b384/adapters/CZ_mf.py)

Při [srovnání z 11. prosince](lexifina.md) jsme obě implementace spustili nad stejnými případy za rok 2026.
U vedlejší živnosti může samotné zaokrouhlení výdajů změnit roční důchodové pojistné o 18 877 Kč.

Po tomto měření přibyl v českém modulu soubor [Anchors.lean](https://github.com/lexifina/lean-tax-models/blob/4771f36b001581fd91cce1a6bb836fdf4b467364/global/europe/cz/lean/CzGlobal/Anchors.lean#L14-L41).
U sazeb a mezí pro rok 2026 uvádí zdroj, verzi a polohu v textu. Lean ověřuje rovnost parametru s uvedenou
hodnotou. [Texty a nástroje pro jejich kontrolu](https://github.com/lexifina/lean-tax-models/blob/4771f36b001581fd91cce1a6bb836fdf4b467364/README.md#related-repositories)
jsou mimo repozitář modelů.

**Rozsah důkazu je vidět u darů.** [Nová věta o odpočtu](https://github.com/lexifina/lean-tax-models/blob/4771f36b001581fd91cce1a6bb836fdf4b467364/global/europe/cz/lean/CzGlobal/Anchors.lean#L111-L113)
potvrzuje, že funkce při základu 1 000 000 Kč a daru 300 000 Kč vrací 150 000 Kč podle obecné meze v § 15.
Pro fyzické osoby ale v roce 2026 zvyšuje [zvláštní zákon](../sources/esbirka/sb-2022-128/2025-02-11.md#-1)
strop na [30 % základu daně](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2025/dary-a-dane-zvyseny-odpocet-prodlouzen).
Při revizi je proto potřeba vedle důkazu o samotné funkci dohledat i související předpisy pro daný rok.

### [lean-cz-law](https://github.com/thewulf7/lean-cz-law) — křížové odkazy v e-Sbírce

Z e-Sbírky vytváří index paragrafů a jejich částí. U nálezu ukládá místo odkazu i cíl, který v indexu chybí.
Jeden nález lze porovnat přímo s našimi daty. Ve znění z 1. ledna 2026 odkazuje § 23a odst. 5 písm. c)
na § 34 odst. 4 a 5, přičemž § 34 v tomto znění obsahuje odstavce 1 až 4.
[Index zákona č. 586/1992 Sb.](https://github.com/thewulf7/lean-cz-law/blob/ab64e72c22c7cb4bcf41c46dc742e37d7d1c45b5/CzLaw/Acts/A1992_586/Index.lean) ·
[Záznam odkazu z § 23a](https://github.com/thewulf7/lean-cz-law/blob/ab64e72c22c7cb4bcf41c46dc742e37d7d1c45b5/CzLaw/Faults/DanglingRef/F0.lean#L113-L119) ·
[Znění v tomto repozitáři](../sources/esbirka/sb-1992-586/2026-01-01.md)

### [lawcheck-cz](https://github.com/cepice/lawcheck-cz) — časová platnost odkazů

Projekt ukládá zvlášť interval účinnosti odkazu a období, kdy existoval jeho cíl. Věta `anyDangling_spec`
dokazuje, že kontrola vrátí kladný výsledek právě tehdy, když v seznamu najde záznam cíle, jehož platnost
skončila nejpozději při začátku účinnosti odkazu. Pro kontrolu citací je důležité prohlédnout také případná
další znění téhož ustanovení. [Definice a důkaz správnosti kontroly](https://github.com/cepice/lawcheck-cz/blob/8489810cdf15168dc46da27ce2776ac19f89097b/lean/Lawcheck.lean)

### [pavelkudrna83/lean-czech-law](https://github.com/pavelkudrna83/lean-czech-law) — odkaz po novele

Nad daty e-Sbírky dohledává novelu, která cílové ustanovení zrušila nebo přečíslovala. V Leanu dokazuje,
že hledaná značka v seřazené osnově opravdu chybí. Přechodná ustanovení a záměrné odkazy na starší znění
posuzuje samostatně. U nálezů jako § 23a výše se tak dá odlišit změna číslování od chyby při čtení předpisu.
[Hledání v osnově](https://github.com/pavelkudrna83/lean-czech-law/blob/cf9113933af2c4bd44343349ee5d99c6b40f278e/lean/Pravo/Zaklad.lean) ·
[Dohledání novely a výjimky](https://github.com/pavelkudrna83/lean-czech-law/blob/cf9113933af2c4bd44343349ee5d99c6b40f278e/docs/metoda.md#L57-L84)

## Formuláře a zaokrouhlování

### [lean-payroll-ca](https://github.com/amacgregor/lean-payroll-ca) — Kanada, srážky ze mzdy

Výchozí výpočet používá zveřejněné vzorce. Odchylky kalkulaček PDOC a WebRAS lze zapnout jednotlivě
nebo jako sadu pro konkrétní kalkulačku. Pro každou verzi parametrů má projekt společné požadavky na sazby,
hranice a zaokrouhlení. Vedle nich ověřuje jednotlivé zaznamenané výplaty. Pro [CzFixes](../model/CzFixes/README.md)
je užitečné, že lze vyčíslit vliv jediné korekce i tehdy, když jich na jednom dokladu působí několik.
[Přepínače odchylek](https://github.com/amacgregor/lean-payroll-ca/blob/215ec44784e3c9cc825592b6b10c51c216f23680/TaxLean/Params.lean#L229-L288) ·
[Společné vlastnosti ročníků](https://github.com/amacgregor/lean-payroll-ca/blob/215ec44784e3c9cc825592b6b10c51c216f23680/TaxLean/Verified.lean) ·
[Případy PDOC z ledna 2026](https://github.com/amacgregor/lean-payroll-ca/blob/215ec44784e3c9cc825592b6b10c51c216f23680/TaxLean/Editions/Jan2026/Pdoc.lean#L10-L46)

### [ustax](https://github.com/arniber21/ustax) — USA, federální přiznání za rok 2024

Stejné přiznání porovnává po položkách v IRS Direct File, v jazyce Catala a v Leanu. Když Direct File hodnotu
nedodá, shoda zbývajících dvou se vykáže zvlášť. To se hodí u [ověření podle EPO](overeni.md), kde formulář
dokládá základ daně a navazující pojistné počítáme sami. V Leanu jsou navíc obecné věty pro řádky 34 a 37
o přeplatku a doplatku. Shodu tří implementací zjišťují testy na konkrétních vstupech.
[Formulář 1040 v Catale](https://github.com/arniber21/ustax/blob/5cf276d182fbbc1c73a2d2dc5ef3151a7288894c/catala/form_1040.catala_en) ·
[Důkazy o řádcích](https://github.com/arniber21/ustax/blob/5cf276d182fbbc1c73a2d2dc5ef3151a7288894c/lean/UsTax/Proofs/Form1040.lean#L27-L43) ·
[Vyhodnocení tří výpočtů](https://github.com/arniber21/ustax/blob/5cf276d182fbbc1c73a2d2dc5ef3151a7288894c/difftest/lean.mjs#L133-L158) ·
[Kontroly Leanu a Cataly](https://github.com/arniber21/ustax/actions/runs/41366694211)

### [OpenReturn](https://github.com/captaincole/OpenReturn) — USA, pojistné ze samostatné činnosti

Pro rok 2025 porovnává [překlad vybraných funkcí z TypeScriptu do Leanu](https://github.com/captaincole/OpenReturn/blob/4ece71c2b4883c325d4bd781a8689181893b9f49/formal/README.md)
s americkým modelem Lexifiny. Na řádku 12 přílohy Schedule SE dokazuje pro celočíselný zisk odlišný od 433 USD
rozdíl nejvýše dolar. Při zisku 433 USD a nulové mzdě se 399,8755 USD na řádku 4a zaokrouhlí na 400 USD.
OpenReturn tak spočítá odvod 62 USD, Lexifina nulu. U [českého případu vedlejší OSVČ](halere.md) už máme
[důkaz o zaokrouhlení a konkrétních částkách](../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean).
Další otázkou je, pro které všechny tržby může zaokrouhlení změnit účast na pojištění.
[Mez rozdílu](https://github.com/captaincole/OpenReturn/blob/4ece71c2b4883c325d4bd781a8689181893b9f49/formal/proofs/SelfEmployment.lean#L39-L65) ·
[Výjimka při 433 USD](https://github.com/captaincole/OpenReturn/blob/4ece71c2b4883c325d4bd781a8689181893b9f49/formal/proofs/SelfEmployment.lean#L96-L112)

### [canadian-tax-lean](https://github.com/evengrey/canadian-tax-lean) — Kanada, formulář dávky pro pracující

Přílohu Schedule 6 počítá po řádcích v centech. Věty pro řádky 30 a 42 omezují rozdíl proti racionálnímu
modelu základní dávky a příplatku na jeden cent pro všechny vstupy daného modelu. Pro EPO je to vzor, jak
u konkrétního řádku zdůvodnit přípustnou odchylku a přitom dál vyžadovat přesnou shodu u jiných řádků.
[Výpočet přílohy](https://github.com/evengrey/canadian-tax-lean/blob/9eb5def04c6300447736447b4aa8545bf2d2571f/CanTax/Forms/LinkedT1AndSched6.lean#L87-L137) ·
[Důkazy obou mezí](https://github.com/evengrey/canadian-tax-lean/blob/9eb5def04c6300447736447b4aa8545bf2d2571f/CanTax/Forms/LinkedT1AndSched6.lean#L169-L198)

## Daně a dávky v Leanu

### [taxlean](https://github.com/akhil-619/taxlean) — Indie, výběr daňového režimu

Pro příjmy bez zvláštních sazeb v roce 2026/27 hledá nejnižší dodatečný odpočet, při kterém starý režim
vychází stejně nebo lépe než nový. Hledání a ověření výsledku jsou samostatné. Z monotonie a kontroly
sousedních částek plyne, že nevyhovuje žádný nižší odpočet. Tabulku nalezených mezí ověřuje další věta.
Stejně postupuje [náš důkaz pro první pásmo](../model/CzLaw/Zdp/PausalniRezim/TradeBoundary.lean).
U obecného [zpětného výpočtu](nastroje.md#zpětný-výpočet) se na monotonii spolehnout nelze.
Čistý příjem může při přechodu mezi režimy i klesnout.
[Hledání a důkaz minima](https://github.com/akhil-619/taxlean/blob/9dceeeac84a749614a62a04132cf0c33152d5782/TaxLean/Regime.lean) ·
[Ověření tabulky](https://github.com/akhil-619/taxlean/blob/9dceeeac84a749614a62a04132cf0c33152d5782/TaxLean/RegimeTable.lean#L68-L89)

### [uk-tax-lean](https://github.com/devitltduk/uk-tax-lean) — Spojené království, rozdělení odpočtu

Model domácnosti pro rok 2026/27 hledá, jak rozdělit nezdanitelnou částku mezi druhy příjmů. Dokazuje,
že pro nalezení nejnižší daně v daném kroku výpočtu stačí prověřit vybrané body na hranicích pásem.
Samostatný test porovnává výpočty s PolicyEngine UK. Podobnou otázkou pro naši
[domácnost](propojene-scenare.md) je, zda výběr několika rozdělení odpočtu nemine nejlepší možnost.
[Důkaz optimálního rozdělení](https://github.com/devitltduk/uk-tax-lean/blob/e44981ef1f03e63095376158e8e6b7a6da1e56e3/UkTax/Optimal.lean) ·
[Srovnání s PolicyEngine](https://github.com/devitltduk/uk-tax-lean/blob/e44981ef1f03e63095376158e8e6b7a6da1e56e3/harness/compare.py) ·
[Běh důkazů a srovnávacích testů](https://github.com/devitltduk/uk-tax-lean/actions/runs/46175726417)

### [coerent-lean](https://github.com/coerent-ro/coerent-lean) — Rumunsko, dividendy, pojistné a DPH

U dosud nevyplacené dividendy vrátí nulový základ. Pokud stav platby neznáme nebo po výplatě chybí doklad
o srážce, výpočet se zastaví a označí chybějící údaj. Pro přechod přes šestinásobek minimální mzdy
dokazuje, kdy zvýšení hrubé dividendy o nejmenší měnovou jednotku sníží částku vyplacenou po odvodech.
V části o DPH zvlášť dokazuje meze zaokrouhleného koeficientu odpočtu. Pro [plán společníka](spolecnik.md)
je cenné hlavně rozlišení neznámé a dosud neprovedené platby.
[Stav výplaty a skok v pojistném](https://github.com/coerent-ro/coerent-lean/blob/1ef499d89b6a51252c0c6d303573c1d531db0e75/lean-poc/RoFiscal/L2/Dividend.lean#L60-L94) ·
[Koeficient DPH](https://github.com/coerent-ro/coerent-lean/blob/1ef499d89b6a51252c0c6d303573c1d531db0e75/lean-poc/RoFiscal/L2/Art300_Gold.lean#L815-L831)

### [austrian-law-lean](https://github.com/haraldschilly/austrian-law-lean) — Rakousko, daň z příjmů

Tarif podle § 33 EStG má zvlášť přesný výpočet a zaokrouhlenou daň. Autor dokazuje, že zaokrouhlená daň
s příjmem neklesá, a také vyčíslí mez chyby zaokrouhlení. Podobnou dvojici tvrzení lze použít u českých
pravidel, kde o výsledku rozhodne jediný haléř.
[Tarif a důkazy o zaokrouhlení](https://github.com/haraldschilly/austrian-law-lean/blob/6c8af022e3310162096ef8fecafde5b0e7d68239/AustrianLawLean/EStG/Tarif.lean)

### [impots-lean](https://github.com/benfavre/impots-lean) — Francie, zdanění domácnosti

Modul počítá daň na jeden rodinný podíl v centech a dokazuje monotonii sazebníku. Testy vedle toho porovnávají
mezivýsledky Leanu se samostatným výpočtem v Pythonu. Pro české přiznání je zajímavé, že tak lze najít
první krok, ve kterém se dva výpočty rozejdou.
[Sazebník a rodinný podíl](https://github.com/benfavre/impots-lean/blob/e3d9a054309dbe26e45e4223112d73fe6ba81854/lean/ImpotsLean/Rules/ImpotSurLeRevenu.lean) ·
[Porovnání mezivýsledků](https://github.com/benfavre/impots-lean/blob/e3d9a054309dbe26e45e4223112d73fe6ba81854/scripts/differential_fuzz.py)

### [lean-canadian-law](https://github.com/richardsondx/lean-canadian-law) — Kanada, Canada Workers Benefit

Vedle odkazů mezi federálními zákony modeluje dávku pro pracující. Dokazuje například, za kterých příjmů
už základní dávka zanikla a příplatek ještě trvá. U jiné vlastnosti autoři přesně označují, kam sahá důkaz
a co vyzkoušeli jen na mřížce vstupů. To se hodí při popisu českých bodů zvratu.
[Výpočet dávky](https://github.com/richardsondx/lean-canadian-law/blob/792658ceff9a7d870c882a6d931c0837dc68ba7d/CaLaw/Rules/CanadaWorkersBenefit.lean) ·
[Dokázané vlastnosti a hranice testů](https://github.com/richardsondx/lean-canadian-law/blob/792658ceff9a7d870c882a6d931c0837dc68ba7d/CaLaw/Rules/CanadaWorkersBenefitProperties.lean)

### [hukum-id-lean](https://github.com/thoriqakbar0/hukum-id-lean) — Indonésie, roční vypořádání daně

Model vrací doplatek, přeplatek nebo přesné vyrovnání. Rozlišuje také chybějící doklad o započitatelné
částce, neověřenou částku a částku z jiného roku. To je přímo využitelné při návrhu vstupu pro české
roční vypořádání, kde má zaplacená nula jiný význam než neznámá výše záloh.
[Vstupy a důvody odmítnutí](https://github.com/thoriqakbar0/hukum-id-lean/blob/1c3cf33b69aea33466321d64c470290cdc79ecaf/HukumID/Tax/PPhAnnualBalanceFacts.lean) ·
[Výpočet salda s odkazy na ustanovení](https://github.com/thoriqakbar0/hukum-id-lean/blob/1c3cf33b69aea33466321d64c470290cdc79ecaf/HukumID/Tax/PPhAnnualBalance.lean)

### [japan-tax-law-lean](https://github.com/Unjuno/japan-tax-law-lean) — Japonsko, daňové rezidentství

Projekt zapisuje důvody pro přiznání rezidentství samostatně a dokazuje, že funkce vrátí kladný výsledek
právě tehdy, když lze některý z nich odvodit. Pro případné rozšíření našeho vstupu o rezidentství ukazuje,
jak rozlišit doložené, chybějící a rozporné skutečnosti.
[Specifikace rezidentství a obě implikace](https://github.com/Unjuno/japan-tax-law-lean/blob/8ce78bda2a2b195724fd25f1efe44f9361af8279/JapanTaxLaw/ResidencySpec.lean) ·
[Možné výsledky posouzení](https://github.com/Unjuno/japan-tax-law-lean/blob/8ce78bda2a2b195724fd25f1efe44f9361af8279/JapanTaxLaw/Verdict.lean)

## Změny pravidel a různé výklady

### [LawDiff](https://github.com/hhr2449/LawDiff) — Čína, zpětná účinnost odpočtu na péči o dítě

Autoři záměrně posunuli počátek vyššího odpočtu z ledna na září 2023. V Leanu dokazují, že jejich přehled
zachytí právě všechny vstupy, u kterých se tím změní přesná roční daň. Musí se současně snížit odpočet
a podle chybného výpočtu zůstat kladný základ. Pro [dopady sněmovních tisků](aviza.md) je to příklad,
jak od přepočtu vybraných poplatníků přejít k popisu celé dotčené skupiny.
[Rozsah modelu rodin s jedním dítětem](https://github.com/hhr2449/LawDiff/blob/3cbf5af80f3e3ff55642ab511a5b22e5061baba8/cases/real/china_deduction_2023/date_audit.md) ·
[Důkaz obou směrů a výše rozdílu](https://github.com/hhr2449/LawDiff/blob/3cbf5af80f3e3ff55642ab511a5b22e5061baba8/LawDiff/Cases/ChinaDeduction2023DateAudit.lean#L95-L136)

### [leanita](https://github.com/allthingssecurity/leanita) — Indie, dva výklady zdanění zisku z akcií

Vedle § 112A zákona z roku 1961 zapisuje v Leanu dvě čtení § 198 zákona z roku 2025. Při jednom zachová
výpočet původní výsledek pro všechny dvojice příjmů a zisků. U druhého lze přesně vymezit, kdy se částky
rozejdou. Podobně lze u [příjmů pro český daňový bonus](otazky.md#1-příjem-podle--6-nebo-7-pro-nárok-na-daňový-bonus--35c-odst-4)
vyčíslit dopad obou čtení bez rozhodnutí, které má právně přednost.
[Tři definice a důkazy shody i rozdílu](https://github.com/allthingssecurity/leanita/blob/7d7b713370cf1d0370bbb8944fdd90be24fa3830/LeanITA/Model.lean#L132-L216)

### [law-semantic-diff](https://github.com/serithemage/law-semantic-diff) — Jižní Korea, změna podmínek kandidatury

Pro dvě verze pravidla hledá řešič Z3 zvlášť případy, kdy oprávnění vzniká a kdy zaniká. U místních voleb
zohledňuje vedle věku také registraci a den účinnosti. Výsledek platí v rozsahu proměnných vymezeném v zadání.
Samostatný zápis v Catale slouží ke srovnání na vybraných vstupech. U českých přechodných ustanovení se stejnou
metodou dá hledat příklad, na kterém záleží na jediném dni.
[Pravidla před změnou a po ní](https://github.com/serithemage/law-semantic-diff/blob/135d720d3730414a973b45ae132c923ac7e5b0bf/examples/election/local_2022.json) ·
[Hledání případu v Z3](https://github.com/serithemage/law-semantic-diff/blob/135d720d3730414a973b45ae132c923ac7e5b0bf/lawdiff/engine.py#L89-L114) ·
[Srovnání s Catalou](https://github.com/serithemage/law-semantic-diff/blob/135d720d3730414a973b45ae132c923ac7e5b0bf/experiments/catala/check.py)

## Odkazy, judikatura a další právní odvětví v Leanu

### [lean-us-law](https://github.com/lexifina/lean-us-law) — USA, kontrola federálních předpisů

V předpisech včetně U.S. Code a Code of Federal Regulations kontroluje, zda citovaný oddíl existuje
a jaký má stav. Zveřejněné nálezy rozlišuje podle toho, zda je dokládá důkaz v Leanu, mechanická kontrola
nebo četba textu. Stejné rozlišení se hodí u podezřelých odkazů z e-Sbírky.
[Druhy dokladů a jejich ověření](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/UsLaw/Kernel/Fault.lean)

### [lean-slovak-law](https://github.com/MartinMikusat/lean-slovak-law) — Slovensko, daně z příjmů a zákoník práce

Modul k zákonu č. 595/2003 Z. z. odděluje tržby, podle kterých se vybírá sazba, od základu, ze kterého
se daň počítá. Při stejném základu alespoň jedno euro dokazuje skok daně živnostníka i firmy po překročení
100 000 eur tržeb o jediný cent. Podobné rozlišení potřebujeme u [hranic paušálního režimu](vysledky.md#kdy-se-paušální-režim-vyplatí).
[Skok u živnostníka](https://github.com/MartinMikusat/lean-slovak-law/blob/10d477b3022cb9776f966e6775dae2fc9a92fbbc/SkLaw/Rules/TaxAct.lean#L390-L420) ·
[Sazby a skoky u firmy](https://github.com/MartinMikusat/lean-slovak-law/blob/10d477b3022cb9776f966e6775dae2fc9a92fbbc/SkLaw/Rules/TaxAct.lean#L422-L503) ·
[Ověření důkazů v Leanu](https://github.com/MartinMikusat/lean-slovak-law/actions/runs/48740309434)

Z § 62 a § 76 zákoníku práce počítá nejkratší výpovědní dobu a nejnižší odstupné podle toho, kdo a z jakého důvodu
pracovní poměr ukončuje a jak dlouho trval. Pro česká pravidla odstupňovaná podle doby trvání je vzorem
zápis hranic. Při kontrole odkazů projekt navíc porovnává vzorek nálezů se zdrojovým textem Slov-Lexu.
[Výpovědní doba a odstupné](https://github.com/MartinMikusat/lean-slovak-law/blob/4364b38bf3a9bef25be9b247b8c8fc2039489b92/SkLaw/Rules/LabourCode.lean) ·
[Kontrola nálezů proti Slov-Lexu](https://github.com/MartinMikusat/lean-slovak-law/blob/4364b38bf3a9bef25be9b247b8c8fc2039489b92/PRECISION.md)

### [eu-law-lean](https://github.com/pzauner/eu-law-lean) — Evropská unie, práva cestujících

U nařízení (ES) č. 261/2004 ukazuje, jak se výsledek pro zpožděný let změní po zohlednění rozsudku
*Sturgeon*. V kódu je vidět, který závěr plyne z textu nařízení a který stojí na judikatuře Soudního dvora EU.
Je to vzor pro výkladovou otázku, kde samotná doslovná citace výsledek nevysvětlí.
[Zrušení a zpoždění letu](https://github.com/pzauner/eu-law-lean/blob/a14af09220c1e154a1f657cfcdc5a1e8aca186de/EuLawLean/Flug/AnnullierungUndVerspaetung.lean)

### [lean-ritsuryo](https://github.com/conao3/lean-ritsuryo) — Japonsko, konec daňové lhůty

Pokud hledání vrátí datum, věta dokazuje, že jde o první přípustný den od původního termínu. Každý přeskočený
den musel být podle zvoleného kalendáře nepracovní. U nás [věta o posledním dni](../model/CzLaw/DanovyRad/Deadlines/Model.lean)
ověřuje pro všechny dny let 2025 až 2028, že výsledek je pracovní. Japonská věta by navíc zachytila posun
z neděle až na úterý v případě, kdy se už v pondělí pracuje.
[Vymezení dnů podle čl. 10](https://github.com/conao3/lean-ritsuryo/blob/0186b8af7d8361e57ac7a1e98f913b7dc4fd0c1a/Ritsuryo/Period/Spec/TaxGeneral10.lean) ·
[Důkaz prvního přípustného dne](https://github.com/conao3/lean-ritsuryo/blob/0186b8af7d8361e57ac7a1e98f913b7dc4fd0c1a/Ritsuryo/Period/Proofs/Rollover.lean#L49-L66)

### [lean-echr](https://github.com/mfurkanakinci/lean-echr) — Evropská úmluva o lidských právech, svoboda projevu

Při kontrole objektivních podmínek zásahu podle čl. 10 nemůže uživatel vynutit kladný závěr tím, že označí
zásah za přiměřený. Model výslovně ponechá posouzení otevřené. Autoři přikládají i pokus o opačný důkaz,
který má Lean odmítnout. Podobně lze testovat, že [převzatá podmínka](../model/CzLaw/README.md) zůstane ve výstupu
odlišitelná od toho, co program sám odvodil.
[Mez posouzení](https://github.com/mfurkanakinci/lean-echr/blob/9a7bfd05213fd872ed86080894723196bccaaece/lean/Echr/Reasoning/Articles8to11Defeasible.lean#L2398-L2419) ·
[Záměrně chybný závěr](https://github.com/mfurkanakinci/lean-echr/blob/9a7bfd05213fd872ed86080894723196bccaaece/lean/NegativeControls/NC26_Art10ObjectiveOnlyCannotBeForcedSat.lean)

### [filing-scrutiny-formalisation](https://github.com/yogkshem-technology/filing-scrutiny-formalisation) — Indie, kontrola soudního podání

U podání k Nejvyššímu soudu může chybět žádost o prominutí zmeškání lhůty. U včasného podání ji kontrola
nevyžaduje, u opožděného hlásí vadu a při neznámém stavu lhůty předává věc člověku. Pravidlo má zápis
v Catale i v Leanu. Pro kontrolu [podkladů](podklady.md) je podstatné, kdy má neznámý údaj zastavit rozhodnutí.
[Pravidlo v Catale](https://github.com/yogkshem-technology/filing-scrutiny-formalisation/blob/b2a0af0e3e1c234f6445c98d1791b33fe7d8a4b0/encoding/src/condonation_delay.catala_en) ·
[Důkaz pro neznámý stav](https://github.com/yogkshem-technology/filing-scrutiny-formalisation/blob/b2a0af0e3e1c234f6445c98d1791b33fe7d8a4b0/lean_slice/FormalSlice/CondonationDelay.lean#L59-L75)

## Další jazyky a spustitelná pravidla

### [nl-law-rocq](https://github.com/grootstebozewolf/nl-law-rocq) — Nizozemsko, daň z příjmů v systému Rocq

U sazebníku pro rok 2026 dává výpočet podle čl. 2.10 Wet IB 2001 při zvýšení příjmu z 38 883 na 38 884 eur
daň o 14,74 centu nižší. Jde o výsledek modelu před konečným zaokrouhlením. Autoři pak navrhují změnu
a dokazují, že upravená daň s příjmem neklesá a mimo úzká pásma u hranic zůstává stejná. Zvláštní skript
kontroluje citace v rozborech proti úřednímu XML. Pro [návrhy zákonů](aviza.md) je užitečný hlavně důkaz,
komu navržená oprava výsledek zachová.
[Protipříklad](https://github.com/grootstebozewolf/nl-law-rocq/blob/7cbb006b47d122f0d3976fe67380681487f3e607/theories/TariefKolomIII.v#L72-L105) ·
[Vlastnosti navržené změny](https://github.com/grootstebozewolf/nl-law-rocq/blob/7cbb006b47d122f0d3976fe67380681487f3e607/theories/TariefKolomIIIWijziging.v#L94-L143) ·
[Kontrola citací](https://github.com/grootstebozewolf/nl-law-rocq/blob/7cbb006b47d122f0d3976fe67380681487f3e607/scripts/check_quotes.py) ·
[Sestavení a kontrola předpokladů](https://github.com/grootstebozewolf/nl-law-rocq/actions/runs/50313768003)

### [OpenFisca Czechia](https://github.com/vlki/openfisca-czechia) — Česko, mzdy a dávky v Pythonu

Testy za leden 2026 porovnávají dvě DPP na 7 000 a 6 000 Kč u jednoho a u dvou zaměstnavatelů.
Kontrolují typ daně, obě pojistná i čistý příjem. Tato dvojice se hodí k rozšíření
[našeho porovnání s OpenFiscou](overeni.md#otevřené-kalkulačky-osvč-a-mezd), které pro říjen 2026
pracuje s jediným příjmem.
[Časová řada hranice pro DPP](https://github.com/vlki/openfisca-czechia/blob/9ed947e8c008ecc9abdbdc0dfb43564a75746a02/openfisca_czechia/parameters/socialni_pojisteni/hranice_u_dpp_pro_povinnost_odvodu.yaml) ·
[Dvě dohody u jednoho a u dvou zaměstnavatelů](https://github.com/vlki/openfisca-czechia/blob/9ed947e8c008ecc9abdbdc0dfb43564a75746a02/openfisca_czechia/tests/pracovni_prijmy_osob/scenare_vice_zamestnani.yaml#L33-L70)

### [Catala](https://github.com/CatalaLang/catala-examples) — Francie, rodinné dávky a daň z příjmů

Ve zdrojovém souboru se střídají články zákoníku sociálního zabezpečení s pravidly a výjimkami v jazyce
Catala. Testy skládají nárok z podmínek u jednotlivých dětí. To je blízké českému daňovému zvýhodnění,
kde záleží na tom, které dítě splňuje podmínky v daném období.
[Články zákoníku vedle pravidel](https://github.com/CatalaLang/catala-examples/blob/7a54cf7ab49c374352e3aa6508bf06f71212e3c6/allocations_familiales/securite_sociale_L.catala_fr) ·
[Testy nároku na dávku](https://github.com/CatalaLang/catala-examples/blob/7a54cf7ab49c374352e3aa6508bf06f71212e3c6/allocations_familiales/tests/tests_ouverture_droits.catala_fr)

V [testu přenosu ztrát](https://github.com/CatalaLang/catala-examples/blob/39006e6364b0cfa7f8754e57415e809deec621eb/impot_revenu/tests/deficits_anterieurs.catala_fr)
jsou roky na vstupu v opačném pořadí. Po uplatnění starší ztráty zůstane jen 100 eur z novějšího roku.
Pro [přenos ztráty u české firmy](dppo.md#přenos-ztráty) je cenná kontrola, ze kterého roku zůstatek pochází.

U Cataly lze ověřovat i samotný zápis pravidel.
[Modul pro Z3](https://github.com/CatalaLang/catala/blob/a7142e887b2e3d72ea75768249263248944abc54/compiler/plugins/proof.ml) kontroluje,
zda [nemůže chybět výsledek nebo se střetnout výjimky](https://github.com/CatalaLang/catala/blob/a7142e887b2e3d72ea75768249263248944abc54/compiler/verification/conditions.mli#L23-L30).
Jinou otázku řeší [formalizace překladu v jazyce F*](https://github.com/CatalaLang/catala/blob/a7142e887b2e3d72ea75768249263248944abc54/doc/formalization/README.md).
Dokládá zachování významu při jednom kroku překladu a otevřeně uvádí
[pomocné tvrzení přijaté bez důkazu](https://github.com/CatalaLang/catala/blob/a7142e887b2e3d72ea75768249263248944abc54/doc/formalization/Catala.Translation.Helpers.fst#L77-L82).

### [Legalese Commons](https://github.com/legalese/commons) — Austrálie, rodinná dávka v jazyce L4

Podle přílohy 1 zákona o rodinné pomoci modeluje příspěvek na nájem a vliv výživného. Jeden test vrací
pro nízké nájemné nulu, jiný při nepokryté formě péče o dítě výslovně říká, že model případ neřeší.
Tento rozdíl lze testovat i u českých rodinných slev. Příklady používají částky z vybraného znění zákona
a předpokládané příjmy domácnosti.
[Vzorce v L4](https://github.com/legalese/commons/blob/f8d09eaf6a9a56aae6929f05ff630ca98712cdd0/subjects/au/a-new-tax-system-family-assistance-act-1999/encodings/baseline-2026-10/fa-formulas.l4) ·
[Nulový nárok a případ mimo rozsah](https://github.com/legalese/commons/blob/f8d09eaf6a9a56aae6929f05ff630ca98712cdd0/subjects/au/a-new-tax-system-family-assistance-act-1999/encodings/baseline-2026-10/fa-cases-formulas.l4#L249-L261)

### [RegelRecht](https://github.com/NederlandseDigitaleDienst/regelrecht) — Nizozemsko, příspěvek na zdravotní pojištění

Pro zákon o příspěvku na zdravotní pojištění ukládá pravidla v YAML s datem účinnosti a odkazem na konkrétní
článek. Čitelné scénáře v Gherkinu určují datum posouzení a načítají související předpisy. Tak lze zachytit
český případ, ve kterém nárok závisí současně na daňovém a pojistném předpisu.
[Pravidla účinná od ledna 2025](https://github.com/NederlandseDigitaleDienst/regelrecht/blob/2c4872fa3b3b575f7056cf65d37fb582ef97a373/corpus/regulation/nl/wet/wet_op_de_zorgtoeslag/2025-01-01.yaml) ·
[Scénáře nároku](https://github.com/NederlandseDigitaleDienst/regelrecht/blob/2c4872fa3b3b575f7056cf65d37fb582ef97a373/corpus/regulation/nl/wet/wet_op_de_zorgtoeslag/scenarios/eligibility.feature)

### [OpenFisca-France](https://github.com/openfisca/openfisca-france) — Francie, daňové a dávkové výpočty v Pythonu

Hranice a sazby daně z příjmů mají v datech vlastní historii. V testech daňové úlevy za péči o děti se
stejný scénář domácnosti vrací v několika zdaňovacích obdobích. Pro naše srovnání s formuláři je to způsob,
jak při přidání nového ročníku dál ověřovat i starý.
[Časové řady sazebníku](https://github.com/openfisca/openfisca-france/blob/f86d4d0a9f676409f0fd30b4f8a05e56a23e7333/openfisca_france/parameters/impot_revenu/bareme_ir_depuis_1945/bareme.yaml) ·
[Scénáře péče o děti za roky 2014–2017](https://github.com/openfisca/openfisca-france/blob/f86d4d0a9f676409f0fd30b4f8a05e56a23e7333/tests/calculateur_impots/yaml/credit_garext.yaml)

### [LogiKEy](https://github.com/cbenzmueller/LogiKEy) — Evropská unie, povinnosti podle GDPR v Isabelle/HOL

Výzkumný příklad pracuje se zjednodušenými pravidly pro zpracování a výmaz údajů. Pomocí deontické logiky
odvozuje, jaká povinnost vznikne po porušení té původní. Přenositelná je otázka, co má model říct o dalším
postupu, když poplatník nesplnil prvotní povinnost.
[Pravidla a odvození povinnosti výmazu](https://github.com/cbenzmueller/LogiKEy/blob/30cdc2ea6f1411d4f1affdeb105c71280635683c/2020-DataInBrief-Data/GDPR_CJ_DDL.thy)

### [SARA](https://nlp.jhu.edu/law/sara_v3/) — USA, daňové případy v Prologu

Výzkumná sada spojuje zjednodušenou verzi ustanovení amerického daňového zákoníku s krátkými příběhy,
formálním zápisem skutkových okolností a očekávaným výsledkem. Pro naše syntetické příklady je zajímavý
zvlášť zápis rodinných událostí s daty, ze kterých se odvodí nárok v konkrétním roce.
[Ustanovení § 1 v Prologu](https://nlp.jhu.edu/law/sara/examples/prolog_section1) ·
[Příběh domácnosti a očekávaná daň](https://nlp.jhu.edu/law/sara/examples/tax_case_8)

## Automatický převod formulářů

U nástrojů pro převod formulářů do kódu je důležité, co si může čtenář zopakovat sám.

- Studie [Law & Order](https://arxiv.org/abs/2610.02792) převádí americké formuláře a pokyny do symbolických
  programů. Autoři opravovali výpočty po polích na jedné sadě přiznání a teprve poté hodnotili 51 jiných
  přiznání z TaxCalcBench. Pro [kontrolu EPO](epo.md) je přenositelné oddělení příkladů pro ladění
  od těch, na kterých se měří výsledek.
- [Pramaana](https://pramaanalabs.ai/blog/ai-can-now-do-your-taxes-with-readable-lean-proofs) popisuje důkazy
  v Leanu 4. Veřejný [klient](https://github.com/pramaana-labs/pramaana-tcb-1040/blob/83d78718b1c17a3baedd7a8a3d2098e0aa49fc4a/README.md) hodnotí přiznání připravená na serveru.
  V repozitáři lze projít [odvození řádku 25c formuláře 1040](https://github.com/pramaana-labs/pramaana-tcb-1040/blob/83d78718b1c17a3baedd7a8a3d2098e0aa49fc4a/proof/ty25-us-005-line-25c.md)
  a rozdíl mezi původními a upravenými očekávanými výsledky. Úplný zdrojový kód modelu v Leanu zde chybí.

## Jak jsme hledali

První výběr pochází z 11. prosince 2026. Dne 19. prosince jsme na GitHubu prohledali názvy, popisy a README
repozitářů. Vedle dotazů `tax language:Lean`, `"income tax" language:Lean in:readme` a
`"e-Sbírka" "Lean" in:readme` jsme použili filtr `created:>2026-12-11` a hledali i projekty v dalších
systémech (Rocq, Isabelle/HOL, Prolog). Výběr jsme rozšířili o odkazy z katalogů a odborných článků.
U nových položek jsme četli konkrétní definice, tvrzení nebo testy. Cizí projekty jsme při druhém průchodu
nesestavovali. U vybraných revizí jsme ověřili výsledek a jednotlivé kroky veřejných kontrol na GitHubu.
Výsledky [dřívějšího spuštění Lexifiny](lexifina.md) se vztahují k tam uvedeným revizím.

- [Lean Law Map](https://lszoszk.github.io/lean-law-map/) rozlišuje kontroly struktury, výpočty a právní
  argumentaci. V [datech z 19. prosince](https://github.com/lszoszk/lean-law-map/blob/9757f37c233e9494874706e1668998a816a7cd25/log.json) je 290 záznamů s `kind = project`.
  Z nich má 128 v `approach.route` jen `A` (struktura a odkazy) a 122 obsahuje `B` (spustitelná pravidla
  s důkazy), včetně kombinací s dalšími přístupy. Jde o [třídění autorů katalogu](https://github.com/lszoszk/lean-law-map/blob/9757f37c233e9494874706e1668998a816a7cd25/SYNTHESIS.md).
- [Awesome Formal Law](https://github.com/lexifina/awesome-formal-law) má v [registru z 18. prosince](https://github.com/lexifina/awesome-formal-law/blob/19f2f023bda9feee3a714fb58fecb022234f5e66/registry.json)
  405 položek včetně nástrojů a zdrojů dat. [Česká sekce](https://github.com/lexifina/awesome-formal-law/blob/19f2f023bda9feee3a714fb58fecb022234f5e66/README.md#L208-L212)
  uvádí vedle tří kontrol předpisů také tento projekt a jeho
  [archivovaného předchůdce](https://github.com/darwin/lean-czech-law). Českou část Lexifiny je potřeba
  hledat mezi modely pro více zemí.
- [Legal formalization resources](https://github.com/legalese/legal-formalization-resources) u projektů rozlišuje, zda ukládají
  text a strukturu předpisu, nebo také rozhodují o konkrétním případu. Zachycuje i
  [rozsah českého modelu v době kontroly](https://github.com/legalese/legal-formalization-resources/blob/87ce3252fab9986576e75727f2004f4740bfc744/README.md#L218).

Katalogy se překrývají a projekty v nich rychle přibývají. Samotná přítomnost souborů v Leanu nevypovídá
o pokrytí zákona. Při čtení důkazu sledujte, které vstupy připouští, které skutečnosti přebírá jako předpoklad
a zda mluví o jediném případu, nebo o všech případech v daném rozsahu.

## Jak index doplňovat

Název vede na živý projekt, ukázky na GitHubu na konkrétní revizi. Při doplnění uveď jurisdikci a předpis,
vyber soubor, na kterém je vidět způsob ověření, a připiš, ke které otázce českého modelu se hodí.
Při další revizi zkontroluj také rok a rozsah porovnávaných pravidel.
