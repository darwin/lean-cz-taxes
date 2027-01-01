# Struktura repozitáře a zdrojové texty

[Dokumentace](README.md) · [Ověření](overeni.md) · [Návrhy zákonů](aviza.md) · [Příbuzné projekty](pribuzne-projekty.md)

Pro toho, kdo chce model číst, rozšiřovat nebo znovu sestavit jeho zdrojové texty. Závazné konvence citací, kódu a
commitů drží [AGENTS.md](../AGENTS.md).

[Architektura](#od-scénáře-k-dokladu) · [Kde začít](#struktura) · [Kontroly](#kontrola-při-vývoji) ·
[Nové pravidlo](#jak-přidat-pravidlo) · [Další období](#jak-přidat-zdaňovací-období) ·
[Nový předpis](#jak-přidat-další-předpis) · [e-Sbírka](#zdroj-dat) · [Vydání](#příprava-vydání)

[Rozhodnutí o modelu a nástrojích](rozhodnuti/README.md) vysvětlují, proč
[výpočet a důkazy sdílejí stejné funkce](rozhodnuti/0001-2026-12-09-model-v-leanu.md),
jak [ověřujeme citace](rozhodnuti/0006-2026-12-09-citace-pravidel.md) a proč
[skládáme řadu let z ročních výpočtů](rozhodnuti/0010-2026-12-11-rada-let.md).
Při změně překladače ověřte [pravidla verzování](rozhodnuti/0017-2026-12-15-verze-scenaru.md)
a aktualizujte [návod k zápisu](scenare.md#verze-zápisu), [gramatiku](gramatika/v1.md)
i [příklady](gramatika/priklady.md). Při změně polí aktualizujte [katalog](gramatika/katalog-v1.json)
a ověřte přes `just check-docs` i výpis `./alenka katalog` pro dotčené cesty.

Katalog čte Python ze souboru a modul [InputNames](../model/CzTax/InputNames.lean) jej vkládá při sestavení.
Proto je v [nastavení Lake](../model/lakefile.toml) také vstupem knihovny `CzTax`. Samotná změna JSON tak
obnoví i vloženou kopii. Jejich shodu porovnává [test gramatiky](../tests/test_grammar.py).

## Od scénáře k dokladu

```mermaid
flowchart TD
    md["Markdown a vložené podklady"] --> compile["alenka"]
    compile --> json["Vstupní JSON"]
    json -->|roční varianty| cli["alenka-model · CzTax.Variants"]
    json -->|řada let| years["years.py"]
    years -->|po jednom roce| cli
    json -->|dph| vat["CzTax.Vat"]
    companyInput["JSON firmy"] -->|dppo| company["CzTax.Company"]
    company --> calendar["payment_calendar.py --dppo"]
    payoutInput["JSON výplaty zisku"] -->|sro| payout["CzTax.Commands a CzTax.Company"]
    vat -->|srovnání forem| forms["legal_form.py"]
    payout --> forms
    cli -->|OSVČ| forms
    cli --> assess["CzTax.Assessment"]
    cli -->|zápočet, skupiny nebo kontrakty| policies["CzViews"]
    policies -->|vstupy podle zvoleného výkladu| assess
    assess --> engine["Roční výpočet v CzLaw"]
    cli -->|režim formulare| fixes["CzFixes"]
    fixes -->|korekce výdajů a koeficientu| engine
    engine --> rows["Částky, řádky a provedené změny"]
    rows -->|prehled| lines["Řádky v CzForms"]
    rows -->|výsledek roku| years
    rows --> table["CzTax.Rows a CzTax.Data"]
    table --> views["presentation.py"]
    views --> terminal["Terminál"]
    views --> page["HTML zpráva"]
    table --> receipt["receipt.py"]
    quotes["Citace a výklady modelu"] --> receipt
    theorems["CzTax.Proofs"] --> selection["proofs.py"]
    selection --> receipt
    receipt --> proof["Doklad --json"]
    proof -->|vyklady| compareViews["interpretations.py"]
    proof --> report["report.py"]
    report --> page
    report --> markdown["Markdown"]
    rows --> cases["Porovnání s vnějšími případy"]
    records["Formuláře a příklady"] --> cases
    quotes --> check["Kontrola citací"]
    law["Znění z e-Sbírky"] --> check
```

Šipky ukazují tok dat. Knihovny mají jediný povolený směr závislosti.
[`CzFixes`](../model/CzFixes/README.md) i [`CzViews`](../model/CzViews/README.md) smějí importovat
[`CzLaw`](../model/CzLaw/README.md). V [`CzForms`](../model/CzForms/README.md) ho používají jen věty, řádky formulářů se
opisují z tiskopisů. Roční výpočet knihovny skládá v [`CzTax`](../model/CzTax/README.md).
Korekce mohou změnit už základ,
ze kterého se vypočítá pojistné. [Příklad s důkazem](halere.md)

U DPFO `alenka preloz` ověřuje i vstup v modelu, ale vrací JSON se zachovanými odkazy na základy.
U řady let předá `years.py` každému ročnímu výpočtu i použitelné výsledky předchozích let.
Pro dohledání původu hodnoty použijte `ukaz`, pro vysvětlení výsledku [roční doklad](vystup.md#doklad-v-json).

[Scénář s evidencí DPH](dph.md) čte přímo `alenka dph`. Volba `--formy` přidá srovnání OSVČ se s.r.o.
Příkazy [`alenka-model dppo`](dppo.md) a [`alenka-model sro`](plany.md#výplata-ze-sro) mají každý vlastní JSON.
Sdílejí pole pro úpravy základu, odpisy, ztráty a omezení výplaty.

## Struktura

[Projekt Lake](../model/README.md) sídlí v `model/`. Z kořene repozitáře ho sestavíte příkazem `./alenka sestav` nebo `just build`. Příkazy
jako `lake build CzLaw` nebo `lake exe alenka-model ../examples/varianty.json` spouštějte přímo v `model/`, aby
[elan vybral verzi Leanu pro tento projekt](rozhodnuti/0030-2026-12-20-projekt-lake.md).

V rozhraní Leanu obsahuje `Other.derivatives` seznam posouzených druhů. Původní úhrn `d` se zapisuje jako
`[d]`, vynechaný jako `[]`. Ve scénářích i JSON zůstává jediný úhrn v `ostatni.derivaty` beze změny.
Každý druh přispívá do základu samostatně, pro příjmové testy se sčítají hrubé příjmy.

[Mapa nástrojů](../tools/README.md) · [Příklady podle situace](../examples/README.md) · [Zdrojová znění předpisů](../sources/README.md)

| Co chcete změnit | Kde začít |
| --- | --- |
| Zápis a diagnostika Markdownu | [Čtení souborů](../tools/scenario_reader.py), [hodnoty a seznamy](../tools/scenario_values.py), [překlad](../tools/scenarios.py), [příkazy](../tools/scenario_cli.py) |
| Vstupní JSON a varianty | [Vstupní pole](../model/CzTax/Input.lean), [profil a pojistné](../model/CzTax/Profile.lean), [dědění](../model/CzTax/Inheritance.lean), [změny proti základu](../model/CzTax/Changes.lean), [skládání](../model/CzTax/Composition.lean), [varianty a výběr roku](../model/CzTax/Variants.lean) |
| Mzdy a dohody | [Načtení rozpisu](../model/CzTax/Employment.lean) a [pravidla souběhů](../model/CzLaw/Zdp/Mzdy/) |
| DPPO a výplata zisku | [Vstup firmy](../model/CzTax/Company.lean), [daň a ztráty](../model/CzLaw/Zdp/Dppo/), [odpisy](../model/CzLaw/Zdp/Odpisy/) |
| DPH | [Evidence dokladů](../model/CzTax/Vat.lean), [vstupy a přiznání](../model/CzTax/Vat/), [výpočet](../model/CzLaw/Dph/Tuzemsko/), [místo plnění](../model/CzLaw/Dph/MistoPlneni/), služby [ze zahraničí](../model/CzLaw/Dph/PrijateSluzby/) a [do zahraničí](../model/CzLaw/Dph/PoskytnuteSluzby/) |
| Roční výpočet a výstup | [Sestavení výpočtu](../model/CzTax/Assessment.lean), [řádky](../model/CzTax/Rows.lean), [formát čísel](../model/CzTax/Format.lean), [data dokladu](../model/CzTax/Data.lean) |
| Příkazy `alenka-model` | [Vstupní bod](../model/Main.lean), [samostatné výpočty](../model/CzTax/Commands.lean) |
| Zobrazení výsledků | [Názvy a jednotky](../tools/presentation.py), [terminál](../tools/scenario_views.py), [HTML](../tools/report_html.py) |
| Roční parametry a odhady | [Params.lean](../model/CzLaw/Zdp/Dpfo/Params.lean) a [Estimate.lean](../model/CzLaw/Zdp/Dpfo/Estimate.lean) |
| Pravidlo a jeho důkaz | [Mapa předpisů a témat](../model/CzLaw/README.md#kde-hledat-další-pravidla), [částky a zaokrouhlení](../model/CzLaw/Basic.lean), [citace](../model/CzLaw/Quote.lean) |
| Mzdy, dohody, zahraniční příjmy | [Payroll](../model/CzLaw/Zdp/Dpfo/Payroll.lean), [Agreements](../model/CzLaw/Zdp/Dpfo/Agreements.lean), [ForeignCredit](../model/CzLaw/Zdp/Dpfo/ForeignCredit.lean) |
| Firma, termíny, DPH | [DPPO](../model/CzLaw/Zdp/Dppo/), [lhůty](../model/CzLaw/DanovyRad/Deadlines/), [registrace](../model/CzLaw/Dph/Registrace/) |
| Formulářová korekce | [Jak přidat korekci](../model/CzFixes/README.md#jak-přidat-korekci-podle-formuláře) a [doklady](../validation/formulare/) |
| Řádky formuláře | [Jak přidat formulář](../model/CzForms/README.md#jak-přidat-formulář) a [příkaz modelu](../model/CzTax/HealthReport.lean) |
| [Spustitelný výklad](../model/CzViews/README.md) | [Zápočet](../model/CzViews/Zdp/Dpfo/ForeignCredit.lean), [skupiny derivátů](../model/CzViews/Zdp/Dpfo/Derivatives.lean) a [kontrakty](../model/CzViews/Zdp/Dpfo/Contracts.lean) |
| Nezávislé ověření | [Vnější případy](../validation/README.md), [formát záznamu](overeni.md#formát-záznamu) a [porovnání s modelem](../tools/external_cases.py) |
| Přenosy, doklad, zpráva | [years.py](../tools/years.py), [receipt.py](../tools/receipt.py), [report.py](../tools/report.py) |
| Kontroly | [Přehled testů](../tests/README.md), [zkoušky s agenty](../tests/e2e/README.md), [justfile](../justfile) a [ověření modelu](overeni.md) |
| Návody | [Rozcestník](README.md), [instrukce pro agenta](../skills/alenka-dane/SKILL.md) a [katalog výpočtů](../skills/alenka-dane/references/vypocty.md) |

## Kontrola při vývoji

- `just check-fast` zkontroluje Markdown, sestaví model, projde místní odkazy a ověří vzorové varianty, diagnostiku,
  shodu dokladů, terminál, HTML, prostředí a staré názvy příkazů. Hodí se po malé změně rozhraní.
- `just check-docs` ověří [formát Markdownu](#kontrola-markdownu), sestaví model, projde místní odkazy
  a spustí označené příklady v dokumentaci. Po změně rozhraní obnovte [přehled příkazů](prikazy.md)
  pomocí `just cli-reference`.
- `just check-links` ověří [webové odkazy a historické revize](overeni.md#kontrola-webových-odkazů).
  Pro instalaci a veřejné formuláře stačí `just check-links --scope core`.
- `just check-epo` stáhne schémata z webu Finanční správy a ověří proti nim [pracovní XML](overeni.md#kontrola-pracovního-xml).
- `just check-report` ověří [ovládání a tisk HTML zpráv v Chromu](overeni.md#kontrola-html-zprávy).
  Příkaz `just update-previews` obnoví náhledy v dokumentaci včetně [galerie](galerie.md).
- `just check-theorems` po změně pravidla nebo věty ověří, že věty
  [odmítnou pokažený výpočet](overeni.md#které-chyby-odmítnou-věty).
- `just fetch` a `just sources` stáhnou exporty e-Sbírky a obnoví [přiložená znění](../sources/README.md).
- `just second-reading` nechá [zákon přečíst dalším modelem](overeni.md#druhé-čtení-zákona) a vypíše, co ještě nikdo
  neposoudil.
- `just case-sources` vypíše, co se změnilo ve [zdrojích vnějších případů](overeni.md#sledování-zdrojů).
- `just related` projde [změny v příbuzných projektech](sledovani/README.md) a nechá agenta napsat zprávu o technikách,
  které se nám hodí.
- `just check` spustí úplnou kontrolu včetně zdrojových znění, citací a vnějších případů.
  Pro tuto kontrolu potřebujete Python 3.11 nebo novější. [Test seznamu programů](../tests/test_run_checks.py)
  čte `lakefile.toml` pomocí `tomllib`. Pro samotné [spuštění Alenky](rychly-start.md#instalace) stačí Python 3.9.
- `just bench` změří medián ze tří samostatných běhů každého příkazu na syntetických scénářích.
  Porovnávejte na stejném stroji. Měření zahrnuje start procesů, sestavení výstupu a jeho velikost v bajtech.
  Zvlášť měří plný doklad a souhrn pro OSVČ i společníka. Výstupy zůstávají jen v paměti.

Kroky `just check` i `just check-docs` běží souběžně, podle počtu jader nejvýš šest najednou. Dlouhé sady se rozdělí
na části. Selhání jednoho kroku ostatní nezastaví a všechna shrne závěr výpisu. Postupný běh spustí
`just check --soubezne 1`. [Seznam kroků](../tools/run_checks.py) používá i CI, důvody uvádí
[rozhodnutí 0059](rozhodnuti/0059-2026-12-25-soubezna-kontrola.md).

`alenka-model --bundle` předá nástrojům rozbalený vstup, výsledky, citace a [katalog vět](../model/CzTax/Proofs.lean).
`alenka` z nich sestaví stejný doklad jako `alenka-model --json`. Při hledání hranic se znovu použije výchozí
výsledek, další body propočítá model po dávkách. Snímek řady let používá jednu sadu citací a pro každý
rok vybere účinné znění.

### Kontrola Markdownu

Pro vývoj potřebujete vedle Leanu, Pythonu a nástroje `just` také `rumdl` v `PATH`.
Projekt nevyžaduje konkrétní verzi, CI používá nejnovější. Nainstalujete ho třeba přes Homebrew nebo pomocí `uv`.

```bash
uv tool install rumdl
```

- `just rumdl` zkontroluje formát dokumentace bez sestavení modelu a bez přístupu k síti.
  Stejná kontrola je součástí `just check-fast`, `just check-docs` a `just check`.
- `just rumdl-fmt` zalomí dlouhé odstavce v souborech s nálezem `MD013` a zopakuje kontrolu.
  Při zalamování se mohou v dotčených souborech posunout i odkazy. Projděte `git diff` a ostatní
  nálezy opravte ručně.

[Pravidla Markdownu](../.rumdl.toml) počítají s řádky do 120 znaků v próze a nadpisech.
Tabulky a bloky kódu si ponechávají šířku. Z HTML používáme pojmenované kotvy a rozbalovací
ukázky (`a`, `details`, `summary`).

Rumdl a [testy dokumentace](overeni.md#kontrola-dokumentace) sdílejí
[výběr souborů](../tools/check_markdown.py) včetně příkladů a pokynů pro agenta.
Generovaná znění v `sources/esbirka/` ověřuje [kontrola otisků](../sources/README.md#jak-ověřit-původ-a-úplnost).

## Prezentace na GitHubu

[Logo Alenky](../tools/alenka.svg) sdílí README se zprávami. GitHub načítá SVG jako samostatný obrázek,
takže jeho rozměry v jednotkách `em` závisejí na výchozí velikosti písma v prohlížeči. Ve zprávách a galerii
se ikona řídí [velikostí písma názvu](../tools/report_identity.css). Štítek vývojové verze má vlastní řádek.

[Náhled pro sdílení](obrazky/alenka.png) vzniká při [obnově náhledů](overeni.md#kontrola-html-zprávy)
ze závěrečného snímku [animace](obrazky/porovnani.svg). Na GitHubu k němu patří tento krátký popis a témata.

> A tool that compares Czech tax and insurance scenarios written in Markdown. Run calculations locally
> with a Lean 4 model, machine-checked proofs and links to Czech statutes.

`alenka` · `czech-republic` · `taxes` · `social-insurance` · `vat` ·
`lean4` · `formal-verification` · `markdown` · `cli`

Změněný náhled je potřeba nahrát ručně v nastavení repozitáře. Wiki a Projects jsou vypnuté, návody
i [backlog](../BACKLOG.md) máme v repozitáři. [Pravidla na GitHubu](https://github.com/darwin/lean-cz-taxes/rules)
nedovolí přepsat historii větve `main` ani přesunout nebo smazat značku `v*`.
Bezpečnostní chyby lze [hlásit soukromě](../CONTRIBUTING.md#jak-nahlásit-chybu).

## Příprava vydání

Vydáváme [zdroje](rozhodnuti/0072-2026-12-26-instalace.md). Výchozí větev `main` sleduje poslední stabilní vydání.
Na [vývojové větvi `dev`](rozhodnuti/0083-2027-01-01-vetve.md) má [verze Alenky](rozhodnuti/0074-2026-12-27-cislo-vydani.md)
příponu `-dev` a první oddíl v [přehledu změn](../CHANGELOG.md) se jmenuje `## Připravujeme YYYY.R`.
[Verze zápisu scénářů](rozhodnuti/0017-2026-12-15-verze-scenaru.md) má vlastní pravidla.

**Zkouška na `dev`.** Na čisté pracovní kopii spusťte `just check-release --preview`. Ověří vývojové označení
v dokumentaci a stejný obsah zdrojového archivu jako při vydání. Odmítne i připravované číslo, pro které už
v místním Gitu existuje značka. Zkouška nevypisuje text vydání, nemění soubory ani nevytváří značku.
Na `dev` ji spouští i CI. Na `main` ověří `just check-release --main` stabilní verzi, archiv a shodu se značkou.

Krátce před vydáním [přejděte na aktuální vydání e-Sbírky](../sources/README.md#jak-přejít-na-novější-vydání).

1. **Připravte commit vydání.** Z ověřeného konce `dev` založte místní větev `release/v2027.2`.
   V [nastavení Lake](../model/lakefile.toml) změňte `2027.2.0-dev` na `2027.2.0`. První oddíl přejmenujte
   na `## Alenka 2027.2`. Doplňte odkaz na instalaci, omezení a případný přechod ze starší verze.
   Spusťte `just update-previews`. Obnoví [odznak](obrazky/verze.svg),
   odstraní upozornění na vývoj a aktualizuje náhledy. Projděte změny a uložte je do commitu.
   Všechny podklady musí být veřejné nebo smyšlené.
2. **Ověřte konkrétní commit.** Na čisté pracovní kopii spusťte `just check` a `just check-report`.
   Projděte také [odkazy a otisky](overeni.md#kontrola-webových-odkazů) přes `just check-links --scope core`
   a [schémata EPO](overeni.md#kontrola-pracovního-xml) přes `just check-epo`. Při změně instalace vyzkoušejte
   [první spuštění](rychly-start.md#instalace) bez předchozího sestavení.
3. **Zkontrolujte zdroje.** `just check-release v2027.2` odmítne vývojovou verzi i nesprávnou značku.
   Pro stabilní verzi vytvoří v paměti ZIP z `HEAD` pomocí `git archive`.
   [Kontrola](../tests/check_release.py) porovná soubory s pracovní kopií, ověří právo spuštění `alenka`
   a hlídá vybrané cesty včetně `report/`, `.tmp/` a `.lake/`. Obsah soukromých údajů nerozpoznává.
   Na chybový výstup vypíše verzi, značku a identifikátor commitu. Na standardní výstup dá text vydání s odkazy
   na tuto značku. Odkazy začnou fungovat po jejím zveřejnění. Řádky každého odstavce spojí, protože GitHub
   by v popisu vydání zalomil text na jejich koncích.
4. **Ověřte commit na GitHubu před vytvořením značky.** Po schválení zveřejnění odešlete commit vydání
   na [dočasnou větev](rozhodnuti/0082-2027-01-01-overeni-vydani.md) `release/v2027.2`. Zkontrolujte, že běh
   [Kontrola modelu](../.github/workflows/check.yml) uspěl pro přesný otisk commitu včetně kontroly archivu.
   Při chybě opravte problém a ověření zopakujte. Značku vytvořte až na úspěšně ověřeném commitu.
5. **Zveřejněte vydání.** Po odeslání značky `v2027.2` na ověřeném commitu
   [CI](../.github/workflows/check.yml) porovná jméno s verzí projektu a zopakuje kontrolu archivu.
   Před publikováním vydání ověřte výsledek pro značku a odkazy v popisu. Na GitHubu stačí automatické
   archivy zdrojů. Zveřejněnou značku nepřesouvejte. [Jak oznámit chybu ve vydaném výpočtu](#chyba-ve-vydaném-výpočtu)
6. **Posuňte `main` na vydaný commit.** Po zveřejnění vydání přepněte na `main` a spusťte
   `git merge --ff-only v2027.2`. Ověřte `just check-release --main` a odešlete `main`.
7. **Otevřete další vývoj na `dev`.** Na větvi `dev` spusťte `git merge --ff-only v2027.2`. Při rozchodu historie
   se zastavte a projděte rozdíly. Nastavte `2027.3.0-dev` a nad dokončené vydání přidejte `## Připravujeme 2027.3`.
   Spusťte `just update-previews`. [Upozornění](../tests/release_docs.py) nabídne dokumentaci a zdroje posledního
   vydání podle prvního oddílu `## Alenka YYYY.R`. Projděte změny, spusťte `just check`, uložte commit a ověřte
   `just check-release --preview`. Odešlete `dev` až s vývojovou verzí. Po úspěchu CI obou větví odstraňte ověřovací
   větev, pokud stále ukazuje na vydaný commit.

### Chyba ve vydaném výpočtu

Uživatel může počítat offline i se starší verzí. [Rychlý start](rychly-start.md#před-podáním-přiznání)
ho proto před podáním odkazuje na popis jeho vydání.

1. Po potvrzení chyby zjistěte na smyšleném příkladu, kterých vydání, období a vstupů se týká. Varování přidejte hned,
   i když oprava ještě není hotová. Patří na konec popisu **každého dotčeného vydání** na GitHubu pod vodorovnou čáru.
2. Uveďte, podle čeho uživatel svůj případ pozná, který výsledek je chybný a zda může být vyšší, nižší nebo obojí.
   Napište, co ověřit ručně a co bude potřeba přepočítat. Příklady ani popis nesmějí obsahovat údaje uživatelů.
3. Přidejte regresní test a opravu vydejte pod novým číslem. Do [přehledu změn](../CHANGELOG.md) opravené verze
   zapište rozsah chyby, její dopad a postup přepočtu. Po zveřejnění doplňte do všech varování odkaz na opravené
   vydání. Původní varování ponechte čitelné i pro lidi, kteří se ke staré verzi vrátí později.

## Místní přenos sestavení při vývoji

Alenku [vydáváme ve zdrojové podobě](rozhodnuti/0072-2026-12-26-instalace.md).
Pro vlastní zkoušky na stejném operačním systému a architektuře si můžete přenést místní sestavení.
Z kořene projektu spusťte `just package-model ~/alenka-model.tar.gz`. Příkaz vypíše platformu a SHA-256 archivu.
Pro opakování zvolte nový název. Balíček obsahuje jen spustitelný program a záznam o sestavení.

Na cílovém počítači potřebujete stejnou verzi projektu včetně textů předpisů, Python 3.9 nebo novější
a kompatibilní systémové knihovny. Pracujte s vlastním archivem.
Před rozbalením ověřte otisk proti původnímu výpisu. Například na macOS použijte
`shasum -a 256 ~/alenka-model.tar.gz`, na Ubuntu `sha256sum ~/alenka-model.tar.gz`.

V kořeni projektu bez dosavadního sestavení spusťte následující příkazy. Přepínač `-k` chrání
existující soubory před přepsáním.

```bash
tar -xzkf ~/alenka-model.tar.gz model/.lake/build/bin/alenka-model model/.lake/build/alenka-model.build.json
./alenka diagnostika
./alenka over examples/scenare/osvc.md
```

Při shodě programu a zdrojů můžete počítat i bez Leanu. Při změně zdrojů Leanu nebo
[katalogu polí](gramatika/katalog-v1.json) přeneste aktuální sestavení nebo spusťte `./alenka sestav`
na stroji s Leanem. Stejný příkaz obnoví záznam po přímém `lake build`.
[Jak kontrola funguje](rozhodnuti/0031-2026-12-20-sestaveny-model.md)

## Jak přidat pravidlo

Příkladem je výpočet rozhodné částky pro vedlejší činnost. V
[modulu OSVČ](../model/CzLaw/SocialniPojistne/Osvc/Model.lean) najdete `annualDecisiveAmount`,
v [citacích](../model/CzLaw/SocialniPojistne/Osvc/Quotes.lean) jeho oporu a ve
[větách](../model/CzLaw/SocialniPojistne/Osvc/Theorems.lean) případy kolem hranice.

1. **Vymezte působnost.** Určete předpis, téma a období. Oddělte údaje převzaté od uživatele,
   pravidlo výpočtu a vynechané situace. Pokud chybí předpis, postupujte podle
   [návodu níže](#jak-přidat-další-předpis).
2. **Zapište funkci.** V doc-komentáři uveďte ustanovení. Zákonnou částku pojmenujte a označte
   `law_rule`. Odvozené veličiny počítejte z pojmenovaných hodnot. Přesné částky uchovejte v `Rat`
   až do místa, kde se mají zaokrouhlit. Definici, jejíž komentář začíná paragrafem, sestavení bez `law_rule` odmítne.
3. **Propojte citaci.** Do `Quotes.lean` přidejte doslovný úryvek, ELI a jména deklarací.
   Výpočet s `law_rule` potřebuje `.rule`. Převzatou podmínku označte `.input`, vyloučený případ
   `.excluded`. Výklad označte `-- MODEL:` a popište v [hranicích](hranice-modelu.md).
   Nevyřešenou otázku [zapište do vlastního souboru a přehledu](otazky.md#správa-otázek).
   Odkazuje-li úryvek na další ustanovení, citujte je také,
   nebo důvod vynechání zapište do [evidence odkazů](overeni.md#odkazy-mezi-ustanoveními).
4. **Dokažte vlastnost.** Uveďte předpoklady. Ověřte také konkrétní vstupy pod hranicí,
   na ní a nad ní. Při změně výsledku pro starší rok doložte důvod.
5. **Zapojte rozhraní.** Zkontrolujte povinná pole, jednotky, výchozí hodnoty a diagnostiku.
   Pro roční doklad propojte skupiny pravidel v `model/CzTax/Data.lean` a `tools/receipt.py`. Při přidání částky
   projděte i rozdíly variant, přenos mezi roky a zprávu. Do překladače Markdownu daňová pravidla nepatří.
6. **Ověřte příklad.** Doplňte test CLI a [návod k zadání](vstup.md). Pokud je k dispozici nezávislý
   výsledek, přidejte [vnější případ](overeni.md#formát-záznamu). Nakonec spusťte `just check`.

## Jak přidat zdaňovací období

Při práci s budoucím rokem rozlišujte pracovní [odhad](vstup/roky.md#rok-bez-vyhlášených-parametrů)
a období s vyhlášenými hodnotami. Model umí pro odhad použít pravidla staršího období.
Předpoklady patří do `Assumption` bez citací a bez `law_rule`.

- [ ] **Znění.** V [manifestu](../sources/manifest.json) doplňte `periods` včetně změn účinných
  během roku, prováděcích předpisů a přechodných ustanovení. Obnovte [zdrojové texty](#zdroj-dat).
- [ ] **Parametry.** V `Params.lean` projděte `Period`, `WageYear`, `Params.all`, volbu podle roku,
  instance `Enacted` a `Params.enacted_cases`. Doplňte citace `.ruleFor` pro nový rok.
- [ ] **Pravidla.** Projděte změny v každém dotčeném tématu včetně pojistného, dohod, záloh,
  přechodů mezi obdobími a termínů následujícího roku. Zvlášť zkontrolujte větve pro nejnovější
  rok a výchozí období odhadů. Spusťte `./alenka sestav` a opravte věty, které už pro nový rok neplatí. Bývají to ty
  s podmínkou `[p.Enacted]`, protože závisí na číslech jednotlivých let.
- [ ] **Výstupy.** V `model/Main.lean` ověřte hlavičky se zněními a příkaz `radky`. U samostatných výpočtů ověřte volbu
      roku v `model/CzTax/Commands.lean`, `model/CzTax/Company.lean` a `model/CzTax/Vat.lean`. V `model/CzTax/Vat/`
      zkontrolujte i meze dat plnění, nákupů a oprav. Vyzkoušejte změnu roku v Markdownu, JSON i v navazující řadě.
      Přidání období samo o sobě nevyžaduje změnu výchozího roku JSON.
- [ ] **Vnější ověření.** K ověřeným obdobím každé korekce přidejte rok až s odpovídajícím
  [záznamem formuláře](overeni.md#ověření-formulářových-korekcí). Nedostupné podklady evidujte
  v [backlogu](../BACKLOG.md#sledovat). Spusťte `just case-sources`, úřady s novým rokem přepisují
  [limity a lhůty na svých stránkách](overeni.md#sledování-zdrojů).
- [ ] **Regrese a návody.** Porovnejte starší období, nový rok a odhad následujícího roku.
  Aktualizujte [rozsah](../README.md#co-model-pokrývá), [parametry](hranice-modelu.md#parametry-jednotlivých-let),
  [ověření podle roku](overeni.md#pokrytí-podle-roku), příklady a instrukce pro agenta.
  Spusťte `just check-docs` a poté `just check`.

## Jak přidat další předpis

Pro předpis zvolte zažitou zkratku nebo krátký název. Jmenný prostor kopíruje cestu
`CzLaw/<předpis>/<téma>/` uvnitř `model/`. K zákonu o daních z příjmů tak patří například
`CzLaw.Zdp.Dpfo` a `CzLaw.Zdp.PausalniRezim`.

1. Přidejte znění do [manifestu](../sources/manifest.json). Předpis, jehož pravidla model používá
   pro celé období, zapište také do `periods.<rok>.acts` se všemi zněními účinnými v tomto období.
   Obnovte [přiložené texty](#zdroj-dat) příkazem `just sources`.
2. V adresáři tématu založte modul s pravidly, `Quotes.lean` a modul s větami.
   Postupujte podle [návodu k pravidlu](#jak-přidat-pravidlo).
3. Přidejte importy nových modulů včetně vět do [CzLaw.lean](../model/CzLaw.lean) a seznam citací tématu
   do `CzLaw.allQuotes`. Lake pak téma sestaví a exportér předá všechny jeho citace ke kontrole.
4. Paragrafy, které model necituje, posuďte v [evidenci ustanovení](overeni.md#necitovaná-ustanovení).
   Předpis, ze kterého potřebujete jen několik ustanovení, zapište do oddílu `vybrane`.
5. Spusťte `just check`.

Samostatné téma s pravidly a citacemi ukazuje [zaokrouhlování](../model/CzLaw/DanovyRad/Rounding/).
Na jiný předpis navazuje [zdravotní pojistné](../model/CzLaw/ZdravotniPojistne/Osvc/).
Změnu ustanovení během období ukazuje [důchodové pojistné](../model/CzLaw/SocialniPojistne/Osvc/).

## Zdroj dat

Původ textů, jejich obnovu a ověření otisků popisují [zdrojová znění předpisů](../sources/README.md). Tady najdete pravidla, podle kterých
se vybírají znění pro jednotlivá období a platnost citací.

Vede-li export totéž znění ve dvou dokumentech, přijme ho `just sources` jen při shodě textu všech uzlů po odstranění
značek a mezer a použije kopii s nižším číslem dokumentu. Počet uzlů v manifestu je počet uzlů této kopie. Znění zákona
č. 592/1992 Sb. účinné od 1. 1. 2026 vede export část čtvrtou pod přílohou 2. Kontrola citací její paragrafy řadí k
normě, takže úryvek z jiného znění téhož paragrafu pokrývá i tuto podobu.

Klíč `periods` v [manifestu](../sources/manifest.json) obsahuje pro každý ročník začátek, konec a předpisy použité v tomto období.
`just sources` pro každý předpis vybere poslední znění účinné k začátku období a všechny změny do jeho konce. Datum
účinnosti u nedatovaného ELI ověří v metadatech. `just check` porovná roky s výčtem `Params.all` v Leanu. Rok s
předpokladem (`Params.assumed`) mezi ně nepatří. Přebírá pravidla období `Params.period` a platí pro něj i obecné věty.
Nevztahují se na něj jen [věty s podmínkou](rozhodnuti/0071-2026-12-26-vety-pro-odhad.md) `[p.Enacted]`. Sestavení
odmítne deklaraci pod `Assumption`, která nese `law_rule` nebo citaci.

### Platnost citací

Číselný parametr období nese rok použití prostřednictvím `LawPeriod`. Úryvek dokládající jeho hodnotu se označuje
`.ruleFor 2026` nebo příslušným jiným ročníkem. Datum účinnosti zdrojového předpisu může patřit do předchozího roku.
Kontrola ověřuje hodnotu pro každý ročník samostatně.

U společného pravidla stačí jeden úryvek, pokud má celý příslušný uzel stejné znění ve všech dotčených letech. Přeřazení
paragrafu pod novou hlavu zachová jeho identitu. Změněný text potřebuje citaci každé podoby, přečíslovaný odstavec
citaci pro každý příslušný rok.

`.inYear` vymezuje roční působnost, `.effectiveFrom` začátek pravidla a `.effectiveUntil` jeho konec. Citace platí pro
znění účinná od uvedeného dne, respektive nejpozději k němu. Pravidlo, které novela nahradila, tak nese konec platnosti
a jeho nástupce začátek (vzor: limity § 38g v `model/CzLaw/Zdp/Dpfo/Quotes.lean`). U každé věty `law_rule` s prvním
parametrem typu `Params` kontrola vyžaduje právní oporu ve všech ročnících. Takto je ověřena například věta `tax16_mono`
o neklesající dani podle § 16.

Celé ustanovení včetně podřízených uzlů [zobrazí `law_show.py`](../sources/README.md#jak-dohledat-ustanovení).
