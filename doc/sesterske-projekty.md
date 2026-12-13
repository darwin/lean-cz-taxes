# Sesterské projekty

[Dokumentace](README.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md) · [Návrhy zákonů](aviza.md)

Výběr veřejných projektů, které převádějí konkrétní předpisy do kódu. U každého je ukázka pravidla,
důkazu nebo testu a námět pro český model. Zdroje ověřeny 11. prosince 2026.

## České předpisy v Leanu

### [lean-tax-models](https://github.com/lexifina/lean-tax-models) — české daně a pojistné OSVČ

Česká část modelu Lexifina ukazuje, co v roce 2025 udělá jediná koruna navíc na hranici paušálního pásma
nebo při vzniku účasti vedlejší OSVČ na důchodovém pojištění. Při srovnání záleží i na znění předpisu.
Modul pro rok 2026 při členění pojistného vynechává případy, kdy 55 % zisku nedosáhne minima podle lednového
znění. Doprovodný projekt zpřístupňuje i výpočet kalkulačky Ministerstva financí pro rok 2025.
[Hraniční případy v Leanu](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzTax/Walls.lean#L38-L51) ·
[Rozsah modulu pro rok 2026](https://github.com/lexifina/lean-tax-models/blob/29d07f179e5acff7b4886e99310751d5471aa00a/global/europe/cz/lean/CzGlobal/Y2026/SelfSocial.lean) ·
[Kalkulačka MF pro rok 2025](https://github.com/lexifina/tax-calculator-search/blob/f9f7c9d3f7616e1d65da563315c7850f5b40b384/adapters/CZ_mf.py)

Obě implementace jsme spustili i nad stejnými případy za rok 2026. U vedlejší živnosti může samotné zaokrouhlení výdajů změnit roční důchodové pojistné o 18 877 Kč. [Naměřené výsledky, rozsah a postup spuštění](lexifina.md)

### [lean-cz-law](https://github.com/thewulf7/lean-cz-law) — křížové odkazy v e-Sbírce

Z e-Sbírky vytváří index paragrafů a jejich částí. U nálezu ukládá místo odkazu i cíl, který v indexu chybí.
Jeden nález lze porovnat přímo s našimi daty. Ve znění z 1. ledna 2026 odkazuje § 23a odst. 5 písm. c)
na § 34 odst. 4 a 5, přičemž § 34 v tomto znění obsahuje odstavce 1 až 4.
[Index zákona č. 586/1992 Sb.](https://github.com/thewulf7/lean-cz-law/blob/ab64e72c22c7cb4bcf41c46dc742e37d7d1c45b5/CzLaw/Acts/A1992_586/Index.lean) ·
[Záznam odkazu z § 23a](https://github.com/thewulf7/lean-cz-law/blob/ab64e72c22c7cb4bcf41c46dc742e37d7d1c45b5/CzLaw/Faults/DanglingRef/F0.lean#L113-L119) ·
[Znění v tomto repozitáři](../sources/esbirka/sb-1992-586/2026-01-01.md)

## Daně a dávky v Leanu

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

## Odkazy, judikatura a další právní odvětví v Leanu

### [lean-us-law](https://github.com/lexifina/lean-us-law) — USA, kontrola federálních předpisů

V předpisech včetně U.S. Code a Code of Federal Regulations kontroluje, zda citovaný oddíl existuje
a jaký má stav. Zveřejněné nálezy rozlišuje podle toho, zda je dokládá důkaz v Leanu, mechanická kontrola
nebo četba textu. Stejné rozlišení se hodí u podezřelých odkazů z e-Sbírky.
[Druhy dokladů a jejich ověření](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/UsLaw/Kernel/Fault.lean)

### [lean-slovak-law](https://github.com/MartinMikusat/lean-slovak-law) — Slovensko, zákoník práce

Z § 62 a § 76 počítá nejkratší výpovědní dobu a nejnižší odstupné podle toho, kdo a z jakého důvodu
pracovní poměr ukončuje a jak dlouho trval. Pro česká pravidla odstupňovaná podle doby trvání je vzorem
zápis hranic. Při kontrole odkazů projekt navíc porovnává vzorek nálezů se zdrojovým textem Slov-Lexu.
[Výpovědní doba a odstupné](https://github.com/MartinMikusat/lean-slovak-law/blob/4364b38bf3a9bef25be9b247b8c8fc2039489b92/SkLaw/Rules/LabourCode.lean) ·
[Kontrola nálezů proti Slov-Lexu](https://github.com/MartinMikusat/lean-slovak-law/blob/4364b38bf3a9bef25be9b247b8c8fc2039489b92/PRECISION.md)

### [eu-law-lean](https://github.com/pzauner/eu-law-lean) — Evropská unie, práva cestujících

U nařízení (ES) č. 261/2004 ukazuje, jak se výsledek pro zpožděný let změní po zohlednění rozsudku
*Sturgeon*. V kódu je vidět, který závěr plyne z textu nařízení a který stojí na judikatuře Soudního dvora EU.
Je to vzor pro výkladovou otázku, kde samotná doslovná citace výsledek nevysvětlí.
[Zrušení a zpoždění letu](https://github.com/pzauner/eu-law-lean/blob/a14af09220c1e154a1f657cfcdc5a1e8aca186de/EuLawLean/Flug/AnnullierungUndVerspaetung.lean)

## Další jazyky a spustitelná pravidla

### [Catala](https://github.com/CatalaLang/catala-examples) — Francie, rodinné dávky

Ve zdrojovém souboru se střídají články zákoníku sociálního zabezpečení s pravidly a výjimkami v jazyce
Catala. Testy skládají nárok z podmínek u jednotlivých dětí. To je blízké českému daňovému zvýhodnění,
kde záleží na tom, které dítě splňuje podmínky v daném období.
[Články zákoníku vedle pravidel](https://github.com/CatalaLang/catala-examples/blob/7a54cf7ab49c374352e3aa6508bf06f71212e3c6/allocations_familiales/securite_sociale_L.catala_fr) ·
[Testy nároku na dávku](https://github.com/CatalaLang/catala-examples/blob/7a54cf7ab49c374352e3aa6508bf06f71212e3c6/allocations_familiales/tests/tests_ouverture_droits.catala_fr)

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

## Jak index doplňovat

Název vede na živý projekt, ukázky na GitHubu na konkrétní revizi. Při doplnění uveď jurisdikci a předpis,
vyber soubor, na kterém je vidět způsob ověření, a připiš, ke které otázce českého modelu se hodí.
Při další revizi zkontroluj také rok a rozsah porovnávaných pravidel.
