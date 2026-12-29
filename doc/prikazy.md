# Příkazy a volby

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Scénáře](scenare.md) · [Výsledky](vystup.md)

Samotné `./alenka` ukáže první kroky a ukázkový příkaz. Všechny příkazy vypíše `./alenka --help`.
Pro volby konkrétního příkazu přidejte `--help` za jeho název, například `./alenka porovnej --help`.
Při překlepu ve volbě vám nástroj nabídne podobný název z možností daného příkazu. Opravu zadejte sami.

České i anglické příkazy a volby mají trvalou podporu. Můžete je kombinovat.
Následující příkazy vrátí stejný [stručný výsledek](vystup.md#stručný-výsledek-pro-agenta).

```bash
./alenka spocitej examples/scenare/osvc.md --souhrn --json
./alenka run examples/scenare/osvc.md --summary --json
./alenka run examples/scenare/osvc.md --souhrn --json
```

Nápověda, zprávy i diagnostika jsou česky pro oba zápisy.
Hodnoty jako `osvc` u šablony nebo `tok` u účelu, názvy polí a formáty JSON zůstávají stejné.

## Který příkaz přijme můj scénář

V záhlaví vyberte příklad podle svého vstupu. **Ano** znamená, že příkaz nad tímto souborem uspěl.
Pomlčka označuje odmítnutou kombinaci. Tabulka ukazuje běžný výpočet bez [porovnání výkladů](#porovnání-výkladů).

<!-- scenare -->

| Příkaz | [Roční DPFO](../examples/scenare/osvc.md) | [Propojený rok](../examples/scenare/rucne.md) | [Řada let](../examples/scenare/roky.md) | [Propojená řada](../examples/scenare/roky-holdingu.md) | [Samostatná DPH](../examples/scenare/dph.md) | [Nemovitosti](../examples/scenare/nemovitosti.md) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `otazky` | ano | ano | ano | ano | ano | ano |
| `over` | ano | ano | ano | ano | ano | ano |
| `over --pripravene` | ano | ano | — | — | ano | ano |
| `over --subjekt ID` | — | ano | — | ano | — | — |
| `preloz` | ano | ano | ano | ano | ano | ano |
| `ukaz` | ano | ano | ano | ano | ano | ano |
| `spocitej` | ano | ano | — | — | — | — |
| `porovnej` | ano | ano | — | — | — | — |
| `zprava` | ano | ano | — | — | — | — |
| `roky` | — | — | ano | ano | — | — |
| `dph` | — | ano | — | — | ano | — |
| `dph --formy` | — | — | — | — | ano | — |
| `nemovitosti` | — | — | — | — | — | ano |
| `prehled` | ano | — | — | — | — | — |
| `dukaz` | ano | — | — | — | — | — |
| `snimek vytvor` | ano | ano | ano | ano | ano | ano |

<!-- /scenare -->

- Pro výběr variant použijte jednu z voleb `--varianta NÁZEV`, `--pripravene` nebo pro
  [průzkum](scenare.md#průzkum-celých-variant) `--pruzkum NÁZEV`. Výběr pomocí `--pripravene`
  [ponechá odhady](scenare.md#výběr-ročních-variant).
  Řada let potřebuje všechny roky kvůli přenosům.
- V [propojeném plánu](scenare.md#propojený-plán) vybírá `--subjekt ID` osobu či firmu pro přehled
  a kontrolu. Doklad může stále obsahovat údaje ostatních. U obou propojených příkladů tabulka
  zkouší výběr firmy, v jednom roce `atelier`, v řadě let `most`.
- `prehled` přijme i propojený plán, když v něm někdo platí zdravotní pojistné OSVČ, například
  [společník se živností](../examples/scenare/spolecnik.md). V ukázce propojeného roku takový člověk není.
- Propojený rok obsahuje [evidenci DPH](dph.md#evidence-v-propojeném-plánu) firmy Ateliér.
  U samostatné evidence s dalšími údaji pro [srovnání právních forem](dph.md#porovnání-s-podnikáním)
  použijte pouze `otazky` a `dph --formy`.

Při [návratu k plánu](podklady.md#jak-navázat-s-agentem) přidá `otazky --predani` poslední potvrzená pole.
Pro roční výsledky je k dispozici [stručný JSON](vystup.md#stručný-výsledek-pro-agenta) přes `spocitej --json --souhrn`.
Po aktualizaci použijte [stručné porovnání snímků](podklady.md#stručné-porovnání-pro-agenta).

## Formuláře EPO podle roku

Pro [EPO](epo.md) vyberte jednu roční variantu DPFO bez odhadu pravidel.
V propojeném plánu uveďte `--subjekt ID` jedné osoby a `--varianta NÁZEV`.
Při načtení přiznání se formulář pozná ze souboru. Bez XML je výchozí volbou plné přiznání pro daný rok.
Pro zkrácené přiznání použijte u `epo navod` nebo `epo export` volbu z posledního sloupce.

<!-- epo -->

| Rok scénáře | Plné přiznání | Zkrácené přiznání pro zaměstnance |
| --- | --- | --- |
| 2020 | `DPFDP5` | `--formular DPFZC1` |
| 2021–2023 | `DPFDP6` | `--formular DPFZC1` |
| 2024–2026 | `DPFDP7` | `--formular DPFZC2` |

<!-- /epo -->

[Co přenášíme do přiznání](epo.md#co-přenášíme) · [Jak zkontrolovat XML](epo.md#kontrola-xml)

## Porovnání výkladů

Možné postupy u zápočtu, derivátů a kontraktů porovná `vyklady`. Totéž umějí s volbou `--vyklady` příkazy `porovnej`,
`zprava` a `snimek vytvor`. Postup s příklady najdete ve [scénářích](scenare.md#porovnání-výkladů), u
[kontraktů](kontrakty.md#porovnání-dopadu-na-daň) a při [přelomu let](kontrakty.md#přelom-let).

## Všechny příkazy a volby

Před příkaz patří `./alenka`. Velká písmena nahraďte vlastní hodnotou. Hranaté závorky označují
nepovinný argument. Povinné volby jsou v prvním sloupci. Nabídka přepínačů se řídí parserem.
Použitelnost závisí i na zvoleném souboru a [účelu výpočtu](scenare.md#stačí-údaje-pro-moji-otázku).

<!-- volby -->

| Příkaz a argumenty | Anglicky | Výsledek | Volby |
| --- | --- | --- | --- |
| `zaloz [SCÉNÁŘ.md]` | `init` | Šablona v Markdownu nebo seznam šablon | `--seznam`, `--sablona NÁZEV`, `--rok ROK`, `--vystup SCÉNÁŘ.md`, `--json` |
| `katalog [KONTEXT] [POLE]` | `catalog` | Přehled polí | `--json` |
| `otazky SCÉNÁŘ.md` | `pending` | Otazníky, odhady a otevřené volby | `--koren ADRESÁŘ`, `--predani`, `--varianta NÁZEV`, `--json` |
| `over SCÉNÁŘ.md` | `check` | Kontrola vstupů a rozsahu | `--koren ADRESÁŘ`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--json` |
| `preloz SCÉNÁŘ.md` | `compile` | Vždy vstupní JSON | `--koren ADRESÁŘ`, `--ceske-nazvy`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--json` |
| `ukaz SCÉNÁŘ.md` | `show` | Rozbalené vstupy a původ | `--koren ADRESÁŘ`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--json` |
| `spocitej SCÉNÁŘ.md` | `run` | Roční výsledek | `--koren ADRESÁŘ`, `--detail`, `--souhrn`, `--vety`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--json` |
| `porovnej SCÉNÁŘ.md` | `diff` | Rozdíly | `--koren ADRESÁŘ`, `--detail`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--vyklady`, `--obe-korekce`, `--json` |
| `zprava SCÉNÁŘ.md` | `report` | Zpráva v Markdownu | `--koren ADRESÁŘ`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--vyklady`, `--obe-korekce`, `--html`, `--ke-sdileni`, `--vystup SOUBOR` |
| `roky SCÉNÁŘ.md` | `years` | Roční výsledky a přenosy | `--koren ADRESÁŘ`, `--detail`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--json` |
| `kontrakty SCÉNÁŘ.md` | `contracts` | Pozice, platby před daní a zůstatky účtů | `--koren ADRESÁŘ`, `--varianta NÁZEV`, `--subjekt ID`, `--striktni`, `--json` |
| `vyklady SCÉNÁŘ.md` | `interpretations` | Porovnání výkladů | `--koren ADRESÁŘ`, `--detail`, `--vety`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--striktni`, `--obe-korekce`, `--json` |
| `dph SCÉNÁŘ.md` | `vat` | Evidence a výpočet DPH | `--koren ADRESÁŘ`, `--formy`, `--json`, `--subjekt ID`, `--varianta NÁZEV`, `--pripravene` |
| `nemovitosti SCÉNÁŘ.md` | `property` | Daň z nemovitých věcí podle listů přiznání | `--koren ADRESÁŘ`, `--json`, `--varianta NÁZEV`, `--pripravene` |
| `prehled SCÉNÁŘ.md` | `health-report` | Řádky přehledu pro zdravotní pojišťovnu | `--koren ADRESÁŘ`, `--subjekt ID`, `--json`, `--varianta NÁZEV`, `--pripravene` |
| `dukaz SCÉNÁŘ.md` | `proof` | Potvrzené výsledky a části bez důkazu, s `--vystup` i soubor Leanu | `--koren ADRESÁŘ`, `--vystup SOUBOR.lean`, `--json`, `--varianta NÁZEV`, `--pripravene` |
| `epo navod SCÉNÁŘ` | `epo guide` | Návod pro EPO | `--subjekt ID`, `--varianta NÁZEV`, `--koren ADRESÁŘ`, `--formular KÓD`, `--vystup SOUBOR`, `--json`, `--html` |
| `epo export SCÉNÁŘ --vystup SOUBOR` | `epo export` | Soubor XML a potvrzení | `--subjekt ID`, `--varianta NÁZEV`, `--koren ADRESÁŘ`, `--formular KÓD`, `--json`, `--zaklad SOUBOR.xml`, `--fu ČÍSLO`, `--nace KÓD` |
| `epo over SCÉNÁŘ PŘIZNÁNÍ` | `epo check` | Kontrola XML | `--subjekt ID`, `--varianta NÁZEV`, `--koren ADRESÁŘ`, `--formular KÓD`, `--vystup SOUBOR`, `--json`, `--html` |
| `epo prepocitej [PŘIZNÁNÍ…]` | `epo recalculate` | Přepočet podaných přiznání | `--detail`, `--json`, `--ptam-se-pro-kamarada` |
| `epo anonymizuj PŘIZNÁNÍ` | `epo anonymize` | XML pro přepočet pod jménem Josef Novák | — |
| `snimek vytvor SCÉNÁŘ` | `snapshot` | Snímek v JSON, s `--vystup` potvrzení | `--koren ADRESÁŘ`, `--vystup SNÍMEK.json`, `--json`, `--varianta NÁZEV`, `--pripravene`, `--pruzkum NÁZEV`, `--subjekt ID`, `--vyklady`, `--obe-korekce`, `--ucel ÚČEL`, `--striktni` |
| `snimek porovnej SNÍMEK.json [NOVÝ.json]` | `compare` | Rozdíly snímků | `--detail`, `--souhrn`, `--json` |
| `sestav` | `build` | Výpis sestavení modelu | — |
| `diagnostika` | `doctor` | Kontrola instalace | `--json` |
| `doplnovani {fish,zsh,bash}` | `completion` | Skript pro shell | — |

<!-- /volby -->

- `--json` vybírá strojový výstup. U příkazů s touto volbou ji lze uvést i před názvem příkazu. `preloz` vypisuje JSON
  vždy. U `zprava` získáte Markdown nebo s `--html` samostatnou stránku. U `epo navod` a `epo over` se `--html` a
  `--json` vzájemně vylučují.
- Pro vlastní data vyberte [nový soukromý soubor](podklady.md). Přesměrování `>` může přepsat starší zprávu.
- Nápovědu zobrazíte volbou `--help` nebo `-h`. Verzi zjistíte přes `./alenka --version`,
  pro [strojové zpracování](rychly-start.md#kontrola-instalace) použijte `./alenka --version --json`.
  [Volby terminálu](scenare.md#výstup-v-terminálu) `--plain`, `--no-color` a `--no-progress`
  můžete zadat před příkazem i za ním.

## Anglické názvy voleb

Přepínače bez druhého názvu, například `--json`, `--html` nebo `--detail`, jsou společné.
Oba názvy jedné volby můžete použít na stejných místech v příkazu a se stejnými hodnotami.

<!-- aliasy -->

| Česky | Anglicky |
| --- | --- |
| `--ceske-nazvy` | `--czech-names` |
| `--formular` | `--form` |
| `--formy` | `--forms` |
| `--fu` | `--tax-office` |
| `--ke-sdileni` | `--share` |
| `--koren` | `--root` |
| `--obe-korekce` | `--both-corrections` |
| `--predani` | `--handover` |
| `--pripravene` | `--ready` |
| `--pruzkum` | `--survey` |
| `--ptam-se-pro-kamarada` | `--asking-for-a-friend` |
| `--rok` | `--year` |
| `--sablona` | `--template` |
| `--seznam` | `--list` |
| `--souhrn` | `--summary` |
| `--striktni` | `--strict` |
| `--subjekt` | `--subject` |
| `--ucel` | `--purpose` |
| `--varianta` | `--variant` |
| `--vety` | `--theorems` |
| `--vyklady` | `--interpretations` |
| `--vystup` | `--out` |
| `--zaklad` | `--base` |

<!-- /aliasy -->

Tabulky obnoví `just cli-reference`. [Kontrola dokumentace](overeni.md#kontrola-dokumentace)
ověří příklady a porovná tabulky s aktuálním rozhraním.
