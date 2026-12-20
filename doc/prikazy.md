# Příkazy a volby cz-tax

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Scénáře](scenare.md) · [Výsledky](vystup.md)

## Který příkaz přijme můj scénář

V záhlaví vyberte příklad podle svého vstupu. **Ano** znamená, že příkaz nad tímto souborem uspěl.
Pomlčka označuje odmítnutou kombinaci. Tabulka ukazuje běžný výpočet bez [porovnání výkladů](#porovnání-výkladů).

<!-- scenare -->

| Příkaz | [Roční DPFO](../examples/scenare/osvc.md) | [Propojený rok](../examples/scenare/rucne.md) | [Řada let](../examples/scenare/roky.md) | [Propojená řada](../examples/scenare/roky-holdingu.md) | [Samostatná DPH](../examples/scenare/dph.md) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `pending` | ano | ano | ano | ano | ano |
| `check` | ano | ano | ano | ano | ano |
| `check --ready` | ano | ano | — | — | ano |
| `check --subjekt ID` | — | ano | — | ano | — |
| `compile` | ano | ano | ano | ano | ano |
| `show` | ano | ano | ano | ano | ano |
| `run` | ano | ano | — | — | — |
| `diff` | ano | ano | — | — | — |
| `report` | ano | ano | — | — | — |
| `years` | — | — | ano | ano | — |
| `dph` | — | ano | — | — | ano |
| `dph --formy` | — | — | — | — | ano |
| `snapshot` | ano | ano | ano | ano | ano |

<!-- /scenare -->

- Pro výběr roční varianty použijte jednu z voleb `--varianta NÁZEV`, `--ready` nebo u propojeného
  plánu `--pruzkum NÁZEV`. Výběr pomocí `--ready` [ponechá odhady](scenare.md#výběr-ročních-variant).
  Řada let potřebuje všechny roky kvůli přenosům.
- V [propojeném plánu](scenare.md#propojený-plán) vybírá `--subjekt ID` osobu či firmu pro přehled
  a kontrolu. Doklad může stále obsahovat údaje ostatních. U obou propojených příkladů tabulka
  zkouší výběr firmy, v jednom roce `atelier`, v řadě let `most`.
- Propojený rok obsahuje [evidenci DPH](dph.md#evidence-v-propojeném-plánu) firmy Ateliér.
  U samostatné evidence s dalšími údaji pro [srovnání právních forem](dph.md#porovnání-s-podnikáním)
  použijte pouze `pending` a `dph --formy`.
- [EPO](epo.md) pracuje s jednou roční variantou za rok 2025 nebo 2026. V propojeném plánu
  uveďte i `--subjekt ID` jedné osoby a `--varianta NÁZEV`.

Při [návratu k plánu](podklady.md#jak-navázat-s-agentem) přidá `pending --predani` poslední potvrzená pole.
Pro roční výsledky je k dispozici [stručný JSON](vystup.md#stručný-výsledek-pro-agenta) přes `run --json --souhrn`.

## Porovnání výkladů

U [zápočtu a derivátů](scenare.md#porovnání-výkladů) porovnejte možné postupy přes `vyklady` nebo
`diff --vyklady`. Pro zprávu a snímek přidejte `--vyklady` k `report` a `snapshot`.
Volba `--obe-korekce` porovná i oba režimy korekcí. U samostatného příkazu `vyklady` stačí sama.

U [kontraktů](kontrakty.md) ověřte před výpočtem pozice příkazem `kontrakty`. S výklady lze přes
`diff` a `report` porovnat i [více let](kontrakty.md#přelom-let). Zkuste třeba tento postup.

<!-- overit -->
```bash
./cz-tax kontrakty examples/scenare/premie.md --strict
./cz-tax diff examples/scenare/premie.md --vyklady --ucel dan --obe-korekce --strict
./cz-tax report examples/scenare/premie.md --vyklady --ucel dan --html
```

## Všechny příkazy a volby

Před příkaz patří `./cz-tax`. Velká písmena nahraďte vlastní hodnotou. Hranaté závorky označují
nepovinný argument. Povinné volby jsou v prvním sloupci. Nabídka přepínačů se řídí parserem.
Použitelnost závisí i na zvoleném souboru a [účelu výpočtu](scenare.md#stačí-údaje-pro-moji-otázku).

<!-- volby -->

| Příkaz a argumenty | Výsledek | Volby |
| --- | --- | --- |
| `init [SCÉNÁŘ.md]` | Šablona v Markdownu nebo seznam šablon | `--list`, `--sablona NÁZEV`, `--rok ROK`, `--out SCÉNÁŘ.md`, `--json` |
| `katalog [KONTEXT] [POLE]` | Přehled polí | `--json` |
| `pending SCÉNÁŘ.md` | Otazníky, odhady a otevřené volby | `--root ADRESÁŘ`, `--predani`, `--varianta NÁZEV`, `--json` |
| `check SCÉNÁŘ.md` | Kontrola vstupů a rozsahu | `--root ADRESÁŘ`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--json` |
| `compile SCÉNÁŘ.md` | Vždy vstupní JSON | `--root ADRESÁŘ`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--json` |
| `show SCÉNÁŘ.md` | Rozbalené vstupy a původ | `--root ADRESÁŘ`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--json` |
| `run SCÉNÁŘ.md` | Roční výsledek | `--root ADRESÁŘ`, `--detail`, `--souhrn`, `--vety`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--json` |
| `diff SCÉNÁŘ.md` | Rozdíly | `--root ADRESÁŘ`, `--detail`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--vyklady`, `--obe-korekce`, `--json` |
| `report SCÉNÁŘ.md` | Zpráva v Markdownu | `--root ADRESÁŘ`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--vyklady`, `--obe-korekce`, `--html`, `--out SOUBOR` |
| `years SCÉNÁŘ.md` | Roční výsledky a přenosy | `--root ADRESÁŘ`, `--detail`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--json` |
| `kontrakty SCÉNÁŘ.md` | Pozice, platby před daní a zůstatky účtů | `--root ADRESÁŘ`, `--varianta NÁZEV`, `--subjekt ID`, `--strict`, `--json` |
| `vyklady SCÉNÁŘ.md` | Porovnání výkladů | `--root ADRESÁŘ`, `--detail`, `--vety`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--ucel ÚČEL`, `--strict`, `--obe-korekce`, `--json` |
| `dph SCÉNÁŘ.md` | Evidence a výpočet DPH | `--root ADRESÁŘ`, `--formy`, `--json`, `--subjekt ID`, `--varianta NÁZEV`, `--ready` |
| `epo guide SCÉNÁŘ` | Návod pro EPO | `--subjekt ID`, `--varianta NÁZEV`, `--root ADRESÁŘ`, `--formular {DPFDP7,DPFZC2}`, `--out SOUBOR`, `--json`, `--html` |
| `epo export SCÉNÁŘ --out SOUBOR` | Soubor XML a potvrzení | `--subjekt ID`, `--varianta NÁZEV`, `--root ADRESÁŘ`, `--formular {DPFDP7,DPFZC2}`, `--json`, `--base SOUBOR.xml`, `--fu ČÍSLO`, `--nace KÓD` |
| `epo check SCÉNÁŘ SOUBOR.xml` | Kontrola XML | `--subjekt ID`, `--varianta NÁZEV`, `--root ADRESÁŘ`, `--formular {DPFDP7,DPFZC2}`, `--out SOUBOR`, `--json`, `--html` |
| `snapshot SCÉNÁŘ` | Snímek v JSON, s `--out` potvrzení | `--root ADRESÁŘ`, `--out SNÍMEK.json`, `--json`, `--varianta NÁZEV`, `--ready`, `--pruzkum NÁZEV`, `--subjekt ID`, `--vyklady`, `--obe-korekce`, `--ucel ÚČEL`, `--strict` |
| `compare SNÍMEK.json [NOVÝ.json]` | Rozdíly snímků | `--detail`, `--json` |
| `build` | Výpis sestavení modelu | — |
| `doctor` | Kontrola instalace | `--json` |
| `completion {fish,zsh,bash}` | Skript pro shell | — |

<!-- /volby -->

- `--json` vybírá strojový výstup. `compile` vypisuje JSON vždy. U `report` získáte Markdown nebo
  s `--html` samostatnou stránku. U `epo guide` a `epo check` se `--html` a `--json` vzájemně vylučují.
- Pro vlastní data vyberte [nový soukromý soubor](podklady.md). Přesměrování `>` může přepsat starší zprávu.
- Nápovědu zobrazíte volbou `--help` nebo `-h`. Verzi zjistíte přes `./cz-tax --version`.
  [Volby terminálu](scenare.md#výstup-v-terminálu) `--plain`, `--no-color` a `--no-progress`
  můžete zadat před příkazem i za ním.

Obě tabulky obnoví `just cli-reference`. [Kontrola dokumentace](overeni.md#kontrola-dokumentace)
ověří příklady a porovná tabulky s aktuálním rozhraním.
