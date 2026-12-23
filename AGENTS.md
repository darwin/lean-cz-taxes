# AGENTS.md — lean-cz-taxes

České právo jako formální model v Leanu 4. Projekt pokrývá vybrané části daní z příjmů fyzických
a právnických osob, paušální režim, mzdy a dohody, pojistné zaměstnanců a OSVČ, zdravotní pojistné
OBZP, DPH včetně služeb přes hranice a lhůty. Výpočty jsou spustitelné funkce, vlastnosti zákona ověřuje jádro Leanu
a doslovné citace ustanovení se strojově kontrolují proti otevřeným datům e-Sbírky.
Co projekt umí, shrnuje [README.md](README.md),
hranice modelu drží [doc/hranice-modelu.md](doc/hranice-modelu.md).

## Pravidla

- **[Rozhodnutí o modelu a nástrojích](doc/rozhodnuti/README.md)** eviduj v `doc/rozhodnuti/` se stálým číslem,
  datem a odkazem z přehledu. U změn zápisu dodržuj
  [pravidla verzování scénářů](doc/rozhodnuti/0017-2026-12-15-verze-scenaru.md).
- **Markdown** zalamuj na 120 znaků podle [.rumdl.toml](.rumdl.toml). Formátuj jen přes `just rumdl-fmt`
  a projdi diff včetně odkazů, ukázek a bloků `berne`. Výběr dokumentů sdílí rumdl s testy dokumentace.
  Generovaná znění v `sources/esbirka/` ověřuje manifest.
- **[Testy](tests/README.md)** patří do `tests/`, sdílené pomocné funkce do `tests/fixtures/`.
  U [E2E zkoušek s agenty](tests/e2e/README.md) zachovej čtyřmístná čísla včetně úvodních nul.
  Zadání bez řešení patří do `tests/e2e/zadani/NNNN.md` a přílohy do `tests/e2e/zadani/NNNN/`.
  Pro každou dvojici čísla a [profilu](tests/e2e/profily.json) nahraď jen poslední výsledek v
  `tests/e2e/vysledky/NNNN/profil/` včetně neúspěšných pokusů. Ulož [přepis a soubory obou návštěv](tests/e2e/postup.md)
  bez dodatečných oprav. Zaznamenej skutečného agenta, verzi, model a `effort` pro každou návštěvu.
  Neznámé údaje nedoplňuj odhadem. Přehled obnov příkazem `just e2e-index`.
  V [komentovaných rozhovorech](examples/rozhovory.md) odkazuj na zadání a konkrétní revizi přepisu.
  Kopie plánů ani příloh tam neukládej. Očekávané chování modelu ověřuj i nezávisle na odpovědích agentů.
  Samostatné ukázky v `examples/` ověřuj přímo podle
  [rozhodnutí 0022](doc/rozhodnuti/0022-2026-12-19-testy-a-overeni.md).
- **Struktura `model/CzLaw/<předpis>/<téma>/`.** Kořen `CzLaw` je české právo, pod ním předpis podle zažité zkratky nebo
  krátkého názvu (`Zdp` = 586/1992 Sb., `Dph` = 235/2004 Sb., `DanovyRad` = 280/2009 Sb., `ZdravotniPojistne` = 592/1992
  Sb., `SocialniPojistne` = 589/1992 Sb.) a pod ním téma, například `Zdp/Dpfo`,
  `Dph/Tuzemsko` nebo `ZdravotniPojistne/Osvc`. Všechna témata uvádí [přehled CzLaw](model/CzLaw/README.md). Jmenný prostor kopíruje cestu od
  `model/` (`CzLaw.Zdp.Dpfo`). Společné věci (peníze, citace) leží přímo v `model/CzLaw/`. Názvy modulů UpperCamelCase
  podle konvence Leanu.
- **Spustitelné výklady** patří do [`model/CzViews/`](model/CzViews/README.md). Smějí importovat jen `CzLaw` z knihoven
  projektu, nemají vlastní `law_rule` ani citace předpisu. V `CzTax` se vybraný výklad použije před
  korekcemi. ID, revizi, předpoklady a přiřazení vstupů zachovej v dokladu podle
  [rozhodnutí 0025](doc/rozhodnuti/0025-2026-12-20-czviews.md).
- **Korekce** patří do samostatné knihovny [`model/CzFixes/`](model/CzFixes/README.md). Ta smí importovat `CzLaw`.
  Opačný import je zakázaný. Korekce nemají `law_rule` ani citace předpisu. Korekce podle formulářů
  patří do `model/CzFixes/Formulare/`. Každá má stálé ID, důvod, přesné hodnoty před úpravou a po ní
  a záznam v `validation/formulare/`, který ji pro dané období dokládá.
  Čistý výpočet a jeho věty nezávisí na chování formuláře.
- **Každé ustanovení v modelu nese citaci.** Definice má v doc-komentáři odkaz na paragraf (`§ 16 odst. 1`)
  a v `Quotes.lean` svého tématu doslovný úryvek; `tools/check_quotes.py` ho ověří proti textu
  znění v `sources/esbirka/`. Úryvek, který v textu není, je chyba buildu (`just check`).
- **Odkaz v citovaném textu nesmí zapadnout.** `tools/check_references.py` hlásí ustanovení, na která pravidlo
  odkazuje a model je necituje, a citace posunuté přečíslováním. Doplň citaci, omezení do `doc/hranice-modelu.md`
  nebo důvod do `validation/odkazy.json` podle [rozhodnutí 0037](doc/rozhodnuti/0037-2026-12-22-odkazy-ustanoveni.md).
- **Citace uvádí druh.** `.rule` dokládá, co deklarace počítá, `.input` podmínku, jejíž splnění model přebírá
  ze vstupu, a `.excluded` ustanovení, které model nepoužije. Počítající deklarace `law_rule` potřebuje aspoň
  jednu citaci `.rule`. Konstrukce modelu bez opory v předpisu atribut `law_rule` nenese.
- **Předpoklad není pravidlo.** Parametr roku, který ještě nebyl vyhlášen, nese struktura `Assumption` bez
  `law_rule` a bez citace. Věta platná po jednotlivých obdobích vyžaduje `[p.Enacted]`.
- **Částka ze zákona je pojmenovaná konstanta `law_rule`**, ne číslo uvnitř pravidla. Kontrola hledá její hodnotu v
  citaci jako částku v Kč, procento, násobek nebo díl (dvanáctinu). Hodnotu odvozenou výpočtem (průměrná mzda) definuj z
  takových konstant bez vlastního čísla.
- **Ustanovení změněné během období cituj v každé podobě**, která v období platila, a doplň přechodné
  ustanovení, které mezi nimi rozhoduje (vzor: § 14 odst. 5 v `model/CzLaw/SocialniPojistne/Osvc/Quotes.lean`).
- **Interpretace a zjednodušení se nepřikrývají.** Kde model zákon zužuje nebo vykládá, stojí to v komentáři
  jako `-- MODEL:` a v `doc/hranice-modelu.md`. Otevřené výkladové otázky patří do `doc/otazky.md`.
- **Parametry roku** (průměrná mzda, minimální mzda) mají vlastní citaci prováděcího předpisu.
- **Vnější případ je záznam, ne odhad.** Do `validation/formulare/` patří jen hodnoty, které oficiální
  formulář pro syntetický vstup skutečně zobrazil, s obdobím, dnem ověření a verzí formuláře. Do
  `validation/priklady/` patří jen částky a dny, které úřední příklad, zkouška, výukový podklad nebo nezávislý
  model skutečně uvádí, s adresou včetně strany a dnem ověření. Kde se model liší, zapiš jeho hodnotu a důvod
  do `odchylky`; hodnoty zdroje neupravuj. Část zdroje, kterou model nepočítá, zapiš s důvodem do `mimoModel`.
  Do formuláře nezadávej osobní údaje a nic neodesílej. Formát popisuje
  [doc/overeni.md](doc/overeni.md#formát-záznamu), přehled v něm obnoví
  `python3 -BEs tools/external_cases.py --write-doc`.
- **Žádná osobní data v repu.** Repo je určené ke zveřejnění a nese jen syntetické scénáře. Soubor se skutečnými
  částkami drží uživatel mimo repo a nástroji ho předává cestou (`model/.lake/build/bin/berne-model <soubor.json>`); do
  repa, commitů ani reportů se jeho obsah nepropisuje.
- **[Scénáře v Markdownu](doc/scenare.md)** se překládají do stávajícího JSON. Rozbalení `zaklad`
  a rozdíly variant počítá Lean, přenosy mezi roky `tools/years.py`. Do překladače nepatří daňová pravidla.
  V dokumentaci, šablonách, příkladech i nástrojích označuj bloky scénářů `berne`.
  Starší značku zachovej ve čtečce, testech zpětné kompatibility a původních záznamech zkoušek.
  Ukázky v `examples/scenare/` a [příběh přes tři roky](examples/denik/README.md) jsou syntetické
  včetně prózy a vložených podkladů. Původ, datum potvrzení a příznak odhadu patří k podkladům.
  Model dostává hodnoty bez těchto doplňků. Neznámý údaj `?` nenahrazuj nulou.
- **[Gramatiku scénářů](doc/gramatika/v1.md)** udržuj při změně zápisu v [EBNF](doc/gramatika/v1.ebnf).
  Při změně vstupů aktualizuj [katalog polí](doc/gramatika/katalog-v1.json) včetně výchozích hodnot a vazeb.
  Pole lze vyhledat přes `./berne katalog varianta osvc.vydaje --json`. Ověř `just check-docs`.
- **[Názvy vstupů](doc/rozhodnuti/0036-2026-12-22-nazvy-scenaru.md)** a pojmenované volby piš zavedenými
  českými výrazy bez diakritiky v `camelCase`. Další zápisy patří do `nazvoslovi` v katalogu.
  V návodech a příkladech používej doporučené názvy. Zachovej čtení starých názvů a výchozí výstup `preloz`.
- **[Příkazy nástroje](doc/rozhodnuti/0032-2026-12-21-berne.md)** mají trvale rovnocenné české a anglické názvy.
  Ve skriptech a testech repozitáře volej `berne` s českými příkazy a volbami.
  Anglické názvy používej v testech, které přímo ověřují jejich podporu.
  Při změně rozhraní udržuj oba tvary na stejném parseru, rozšiř [testy shody](tests/test_aliases.py)
  a obnov přehled přes `just cli-reference`.
- **Pro práci s uživatelovým scénářem** slouží [`skills/cz-taxes/SKILL.md`](skills/cz-taxes/SKILL.md).
  Při změnách rozhraní udržuj jeho příklady a odkazy v souladu s příkazy a dokumentací.
- **Identifikátory anglicky, komentáře v kódu česky bez diakritiky** (Lean doc-komentáře, Python docstringy
  i řádkové komentáře). Doslovné citace zákona v `Quotes.lean` zůstávají
  s diakritikou, protože se porovnávají s oficiálním textem. Dokumentace a report česky s diakritikou;
  commit messages podle sekce Commity.

## Commity

**Formát:** `<scope>: <popis>` na prvním řádku, bez conventional-commits prefixů (`feat:`, `fix:`, …).
Scope je oblast repa, ne typ změny.

- **Předmět** má jedinou větu česky **bez diakritiky**, s malým počátečním písmenem a bez tečky na konci.
  Celý první řádek včetně scope má nejvýše 72 znaků.
  Zkratky a vlastní jména drží přirozené psaní (`DPFO`, `CLI`, `Lean`, `JSON`). Jediný povolený ne-ASCII znak
  je `§`. Rozkazovací způsob jako dosud (`over rozsah mesicu`, `pridej vetu o …`).

- **Scope** je jednoslovný lowercase slug podle hlavního důvodu změny. Oprava výpočtu nebo důkazu DPFO má scope
  `dpfo`, i když vyžaduje nové pole JSON, úpravu příkladu, citaci nebo doplnění návodu. Scope `cli`
  použij, když je cílem samotné rozhraní, například validace JSON, hlášení chyby nebo zobrazení tabulky.
  Oblasti spoj `+` jen tehdy, mají-li v témže logickém celku rovnocennou úlohu. Bez scope jen výjimečně
  u změny napříč celým repem.

  | scope | oblast |
  | --- | --- |
  | `dpfo` | model DPFO v `model/CzLaw/Zdp/Dpfo/` a mzdy v `model/CzLaw/Zdp/Mzdy/` |
  | `dppo` | daň firmy, odpisy a výplata zisku (`model/CzLaw/Zdp/Dppo/` a `model/CzLaw/Zdp/Odpisy/`) |
  | `dph` | registrace, doklady, přiznání a služby přes hranice v `model/CzLaw/Dph/` |
  | `pausal` | paušální režim v `model/CzLaw/Zdp/PausalniRezim/` (pásma, paušální daň, zálohy, věty, citace) |
  | `rad` | témata v `model/CzLaw/DanovyRad/` |
  | `zdravotni` | témata v `model/CzLaw/ZdravotniPojistne/` (OSVČ, zaměstnanci a OBZP) |
  | `socialni` | témata v `model/CzLaw/SocialniPojistne/` (OSVČ, zaměstnanci a účast na pojištění) |
  | `law` | společné moduly `model/CzLaw/Basic.lean`, `model/CzLaw/Quote.lean`, kořen `model/CzLaw.lean` a zdaňovací období doplněná napříč předpisy |
  | `formulare` | korekce podle úředních formulářů v `model/CzFixes/Formulare/`, jejich doklady a ověření |
  | `cli` | uživatelské rozhraní příkazů `berne` a `berne-model`, vstup, diagnostika a výstup |
  | `tools` | skripty v `tools/` |
  | `tests` | společné vybavení testů a zkoušky s agenty v `tests/` |
  | `sources` | texty předpisů v `sources/esbirka/` |
  | `docs` | `README.md`, `doc/`, `AGENTS.md` |
  | `build` | `model/lakefile.toml`, `model/lean-toolchain`, `model/lake-manifest.json`, `justfile`, CI |

  Nový předpis nebo téma dostane jednoslovný scope odvozený od svého adresáře.

- **Tělo** odděl od předmětu prázdným řádkem. Napiš ho česky bez diakritiky v celých větách.
  Každá věta začíná velkým písmenem a končí tečkou. Vysvětli důvod změny a podle potřeby přidej
  ustanovení zákona, konkrétní scénář nebo ověřený výsledek. U triviální opravy lze tělo vynechat.

- **Trailery** odděl od těla prázdným řádkem. U práce vytvořené modelem uveď `Model: <varianta> (<effort>)`
  s úplným názvem varianty modelu a nastavením effortu, např. `Model: GPT-6 Astra (max)`. Effort neodhaduj,
  přečti ho z nastavení session: Claude Code ho má v `$CLAUDE_EFFORT`, Codex v `model_reasoning_effort`
  (`~/.codex/config.toml`, pokud ho session nepřepsala). Při zapracování číslované revize přidej
  `Revize: <číslo>/<počet>`. Zachovej původní spoluautorství.

- **Jeden commit, jeden logický celek.** Oprava nad rámec úkolu jde do vlastního commitu. Commit nesmí
  rozbít `just check`.

- **Commituj jen explicitní cesty** (`git commit -- <cesty>` nebo `git add <cesty>`), nikdy `git add -A` ani
  `git commit -a`: v repu může souběžně pracovat víc agentů.

- **Žádná osobní data** v popisu ani těle (viz Pravidla). Repo je veřejné.

- **Nepushuj bez výslovné žádosti.** Historie na GitHubu se nepřepisuje.

## Příkazy

Příkazy níže spouštěj z kořene repozitáře. Pro přímé volání `lake` přejdi do [model/](model/README.md),
aby `elan` použil správnou verzi Leanu.

- `./berne sestav` nebo `just build` — sestaví model a ověří všechny věty.
- `./berne zaloz --seznam --json` — nabídka [šablon a období](doc/podklady.md#začněte-šablonou) pro nový scénář.
- `./berne over examples/scenare/osvc.md` — ověří zápis i vstup v modelu.
- `./berne dph examples/scenare/dph.md --formy --json` — spočítá DPH z dokladů a porovná právní formy.
- `model/.lake/build/bin/berne-model dppo examples/dppo.json` — spočítá daň firmy a její vypořádání.
- `just rumdl` — [kontrola Markdownu](doc/vyvoj.md#kontrola-markdownu) bez sestavení a bez sítě.
- `just rumdl-fmt` — zalomení dlouhých odstavců a nová kontrola.
- `just check-fast` — kontrola Markdownu, sestavení, odkazy a vybrané testy scénářů, rozhraní a dokladu.
- `just bench` — medián běhů CLI nad syntetickými příklady.
- `just check-docs` — Markdown, sestavení, místní odkazy, kotvy a [spustitelné ukázky](doc/overeni.md#kontrola-dokumentace).
- `just cli-reference` — obnoví [příkazy a volby](doc/prikazy.md) z parseru a běhů nad syntetickými scénáři.
- `just check-links` — ověří [webové odkazy, úřední soubory a historické revize](doc/overeni.md#kontrola-webových-odkazů).
- `just check-epo` — ověří [pracovní XML](doc/overeni.md#kontrola-pracovního-xml) proti XSD podporovaných formulářů z webu Finanční správy. Běžné testy pracují
  bez sítě.
- `just check-report` — [HTML zprávy v Chromu](doc/overeni.md#kontrola-html-zprávy) včetně tisku. `just update-previews` navíc obnoví náhledy zprávy a
  terminálu.
- `just check` — sestavení, kontrola dokumentace, přiložených textů, citací, odkazů mezi ustanoveními a historických
  znění, testy nástrojů a CLI a shoda s vnějšími případy v `validation/formulare/` a `validation/priklady/` s přehledem
  pokrytí.
- `just fetch` — stáhne exporty e-Sbírky uvedené v manifestu do `.tmp/esel/.bulk` a ověří jejich velikost a SHA-256.
- `just sources` — z ověřených exportů znovu vytvoří znění v `sources/esbirka/` a zapíše jejich otisky do manifestu
  (`tools/source_manifest.py build` a `record`).
