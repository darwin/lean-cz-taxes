# Struktura repozitáře a zdrojové texty

Pro toho, kdo chce model číst, rozšiřovat nebo znovu sestavit jeho zdrojové texty. Závazné konvence citací, kódu a commitů drží [AGENTS.md](../AGENTS.md).

## Struktura

| cesta | obsah |
| --- | --- |
| [`CzLaw/`](../CzLaw/README.md) | právní model v Leanu, ukázka výpočtu s citacemi a důkazem, přehled témat |
| `CzLaw/Basic.lean` | přesné racionální částky v Kč a společné zaokrouhlení |
| `CzLaw/Quote.lean` | struktura a druh citace, export číselných hodnot ke kontrole (společné) |
| `CzLaw/DanovyRad/Rounding/` | pravidla a citace, zákon č. 280/2009 Sb.: zaokrouhlení daně (§ 146) |
| `CzLaw/Zdp/Dpfo/Params.lean` | období (`Period`), parametry roku (`Params`) vyhlášené nebo zadané předpokladem a částky ze zákona |
| `CzLaw/Zdp/Dpfo/Estimate.lean` | rok bez vyhlášených parametrů: předpoklad mezd odvozený z růstu, bez `law_rule` |
| `CzLaw/Zdp/Dpfo/Model.lean` | DPFO: výpočet (`compute`), peníze po dani (`cash`) a po pojistném (`cashAfterPremiums`) |
| `CzLaw/Zdp/Dpfo/Theorems.lean` | obecné vlastnosti výpočtu a konkrétní první kladná daň zaměstnance |
| `CzLaw/Zdp/Dpfo/Cliffs.lean` | skoky, pásmo do bodu zvratu a početní regrese |
| `CzLaw/Zdp/Dpfo/Quotes.lean` | DPFO: doslovné citace ustanovení |
| `CzLaw/ZdravotniPojistne/Osvc/Model.lean` | zdravotní pojistné OSVČ, zákon č. 592/1992 Sb.: vyměřovací základ, minimum a roční pojistné (§ 2 a § 3a), v paušálním režimu základ pásma a záloha (§ 3a odst. 5 až 7 a § 8a) |
| `CzLaw/ZdravotniPojistne/Osvc/Advances.lean` | měsíční zálohy běžné OSVČ a vypořádání zaplaceného pojistného |
| `CzLaw/ZdravotniPojistne/Osvc/Theorems.lean` | vlastnosti pojistného, hranice minima a částky roku 2026 |
| `CzLaw/ZdravotniPojistne/Osvc/Quotes.lean` | zdravotní pojistné OSVČ: doslovné citace ustanovení |
| `CzLaw/ZdravotniPojistne/Obzp/` | měsíční pojistné osoby bez zdanitelných příjmů podle § 3b |
| `CzLaw/SocialniPojistne/Osvc/Model.lean` | důchodové pojistné OSVČ, zákony č. 589/1992 Sb. a č. 155/1995 Sb.: účast na pojištění, rozhodná částka, vyměřovací základ, roční pojistné, minimální zálohy a roční vypořádání, v paušálním režimu základ pásma, záloha a pojistné (§ 5b odst. 3 a § 14 odst. 3) |
| `CzLaw/SocialniPojistne/Osvc/Theorems.lean` | vlastnosti pojistného, hranice účasti při vedlejší činnosti, minimální zálohy pro oba roky a vypořádání podle zákona č. 90/2026 Sb. |
| `CzLaw/SocialniPojistne/Osvc/Quotes.lean` | důchodové pojistné OSVČ: doslovné citace ustanovení včetně obou podob § 14 odst. 5 |
| `CzLaw/Zdp/PausalniRezim/Band.lean` | pásmo paušálního režimu, které sdílí model režimu s oběma modely pojistného |
| `CzLaw/Zdp/PausalniRezim/Model.lean` | paušální režim, zákon č. 586/1992 Sb.: rozhodné příjmy a přípustná pásma (§ 2a), paušální daň (§ 7a), paušální zálohy (§ 38lk) a roční částka |
| `CzLaw/Zdp/PausalniRezim/Theorems.lean` | vlastnosti pásem, vypořádání záloh, zálohy a roční částky roku 2026 a srovnání s běžným zdaněním |
| `CzLaw/Zdp/PausalniRezim/Advance.lean` | paušální záloha podle roku a pásma včetně přirážky EET OFF od roku 2027 |
| `CzLaw/Zdp/PausalniRezim/BreakEven.lean` | důkazy bodů zvratu pro všechna pásma a rodinné slevy |
| `CzLaw/Zdp/PausalniRezim/Quotes.lean` | paušální režim: doslovné citace ustanovení |
| `CzLaw/Dph/Registrace/` | obrat a den vzniku plátcovství podle § 4a a § 6 zákona č. 235/2004 Sb. |
| [`CzFixes/`](../CzFixes/README.md) | korekce výpočtu, důvody oddělení od `CzLaw` a postup přidání korekce podle [úředních formulářů](../CzFixes/Formulare/) |
| `Main.lean` | CLI `dpfo` pro varianty daně a pojistného |
| [`cz-tax`](../cz-tax) | [scénáře v Markdownu](scenare.md), čtení bloků v `tools/scenario_reader.py`, překlad v `tools/scenarios.py`, výstupy v `tools/scenario_cli.py` |
| `sources/esbirka/<předpis>/<znění>` | text znění vygenerovaný z otevřených dat e-Sbírky (needitovat, otisky hlídá `just check`) |
| `tools/` | extrakce z e-Sbírky, kontrola citací, ověření nálezu, testy příkazů a porovnání s vnějšími případy |
| `examples/` | syntetické varianty s očekávaným výstupem a vnější případy k porovnání s modelem: řádky oficiálních formulářů (`formulare/`) a úřední, zkouškové a výukové příklady (`priklady/`) |
| `doc/` | dokumentace, rozcestník je v [README](../README.md#dokumentace) |

## Jak přidat další předpis

Číselný parametr období nese rok použití prostřednictvím `LawPeriod`. Úryvek dokládající jeho hodnotu se označuje `.ruleFor 2026` nebo příslušným jiným ročníkem. Datum účinnosti zdrojového předpisu může patřit do předchozího roku. Kontrola ověřuje hodnotu pro každý ročník samostatně.

Struktura je `CzLaw/<předpis>/<téma>/` a jmenný prostor ji kopíruje (`CzLaw.Zdp.Dpfo`). Předpis se jmenuje
zažitou zkratkou nebo krátkým názvem (`Zdp` = zákon o daních z příjmů, `DanovyRad`, `ZdravotniPojistne` = zákon
o pojistném na veřejné zdravotní pojištění, `SocialniPojistne` = zákon o pojistném na sociální zabezpečení,
`Dph` = zákon o dani z přidané hodnoty); pod ním téma, protože jeden zákon může nést víc samostatných výpočtů (`Zdp/Dpfo`,
`Zdp/PausalniRezim`, `ZdravotniPojistne/Osvc`).

1. Přidejte znění do `sources/manifest.json` a obnovte přiložené texty příkazem `just sources`. Předpis, jehož pravidla model používá pro celé období, zapište také do `periods.<rok>.acts` se všemi zněními účinnými v tomto období.
2. Přidejte modul s pravidly a modul `Quotes.lean` ve stejném tématu. Právně významné deklarace označte atributem `law_rule`. V citaci uveďte druh (`.rule`, `.input`, `.excluded`), jména deklarací, znění, cestu ELI a doslovný úryvek. Částku ze zákona zaveďte jako samostatnou číselnou konstantu `law_rule`, její citace musí částku obsahovat.
3. Přidejte importy nových modulů (včetně vět) do kořene `CzLaw.lean` a seznam citací tématu do `CzLaw.allQuotes`. Tím Lake téma při sestavení zpracuje a exportér předá všechny jeho citace ke kontrole.
4. Spusťte `just check`. Samostatné téma s pravidly a citacemi ukazuje `CzLaw/DanovyRad/Rounding/`, téma navazující na jiný předpis `CzLaw/ZdravotniPojistne/Osvc/`. Téma, jehož ustanovení se během období změnilo, ukazuje `CzLaw/SocialniPojistne/Osvc/`.

## Zdroj dat

[Manifest dávky](../sources/manifest.json) uvádí vydání, URL, velikost a SHA-256 každého exportu, původní ELI, účinnost a očekávaný počet uzlů každého znění. Příkaz `just fetch` ověří tři archivy (cca 1,8 GB) před nahrazením místních souborů. `just sources` ověří jejich totožnost, účinnost nedatovaného sdělení podle metadat a propojení fragmentů před zveřejněním celé sady. Vede-li export totéž znění ve dvou dokumentech, přijme ho jen při shodě textu všech uzlů po odstranění značek a mezer a použije kopii s nižším číslem dokumentu. Počet uzlů v manifestu je počet uzlů této kopie. Znění zákona č. 592/1992 Sb. účinné od 1. 1. 2026 vede export část čtvrtou pod přílohou 2. Kontrola citací její paragrafy řadí k normě, takže úryvek z jiného znění téhož paragrafu pokrývá i tuto podobu.

Klíč `periods` obsahuje pro každý ročník začátek, konec a předpisy použité v tomto období. `just sources` pro každý předpis vybere poslední znění účinné k začátku období a všechny změny do jeho konce. Datum účinnosti u nedatovaného ELI ověří v metadatech. `just check` porovná roky s výčtem `Params.all` v Leanu. Rok s předpokladem (`Params.assumed`) mezi ně nepatří: přebírá pravidla období `Params.period`, věty s podmínkou `[p.Enacted]` se na něj nevztahují a sestavení odmítne deklaraci pod `Assumption`, která nese `law_rule` nebo citaci. U společného pravidla stačí jeden úryvek, pokud má celý příslušný uzel stejné znění i v druhém roce. Přeřazení paragrafu pod novou hlavu zachová jeho identitu. Změněný text potřebuje citaci každé podoby, přečíslovaný odstavec citaci pro každý příslušný rok. `.inYear` vymezuje roční působnost, `.effectiveFrom` začátek pravidla a `.effectiveUntil` jeho konec: citace platí pro znění účinná od uvedeného dne, respektive nejpozději k němu. Pravidlo, které novela nahradila, tak nese konec platnosti a jeho nástupce začátek (vzor: limity § 38g v `CzLaw/Zdp/Dpfo/Quotes.lean`). U každé věty `law_rule` s prvním parametrem typu `Params` kontrola vyžaduje právní oporu ve všech ročnících. Takto je ověřena například věta `tax16_mono` o neklesající dani podle § 16.

Po obnově zapíše `just sources` do manifestu SHA-256 každého přiloženého souboru. `just check` ověřuje otisky i to, že každé deklarované znění má právě soubory JSONL a Markdown, takže ruční úprava textu znění, chybějící nebo přebytečný soubor kontrolou neprojde. Nezávislé sestavení jinam porovná s manifestem `python3 -BEs tools/source_manifest.py verify --out <adresář>`.

Adresy vydavatele poskytují denní export. Pokud už obsahují novější dávku, použijte archivované soubory odpovídající hashům, např. `just bulk=/cesta/k/davce sources`. Pro běžný `just check` jsou potřebná znění přiložena v repozitáři.

Jedno ustanovení včetně jeho podřízených uzlů zobrazíte takto:

```bash
python3 tools/law_show.py sources/esbirka/sb-1992-586/2026-08-01.jsonl norma/cast_1/par_16
```
