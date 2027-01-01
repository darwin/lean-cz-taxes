# Změny pro uživatele

## Připravujeme 2027.2

**Oprava kráceného odpočtu DPH.** Alenka 2027.1 mohla u nákupů s účelem `kraceny` odečíst víc DPH, než je správně.
Odpočet nekrátila v roce, za který vyšel záporný součet plnění s nárokem na odpočet i osvobozených plnění bez nároku.
To se stane třeba po stornu loňského prodeje s daní a loňské osvobozené služby do zahraničí.

- **Svůj případ poznáte** v souhrnu `kraceni` ve výsledku DPH. Jsou-li `sNarokem` i `bezNaroku` záporné, rok
  přepočítejte.
- **Nový vypořádací koeficient** zadejte i jako zálohový pro následující rok.

## Alenka 2027.1

**První stabilní vydání Alenky** má pevně dané zdroje, které prošly [kontrolami](doc/overeni.md) a zkouškou instalace.
Pravidla i důkazy píšou jazykové modely. Projekt zatím formálně neposoudil žádný daňový odborník.

Na svém počítači spočítáte daň z příjmů a pojistné za roky 2020 až 2027
a porovnáte třeba dvě varianty výdajů OSVČ, rozdělení zvýhodnění na dítě nebo výplatu zisku ze dvou firem.
Uvidíte, která změna rozhodla a z jakých pravidel výpočet vychází.

- **V [galerii](doc/galerie.md)** najdete šest ukázek se smyšlenými údaji. U každé je snímek zprávy
  a příkaz, kterým si ji vytvoříte sami.
- **Pro vlastní výpočty** stáhněte zdroje Alenky. [Instalaci](doc/rychly-start.md#instalace) na macOS, Ubuntu
  nebo [Windows přes WSL](doc/rychly-start.md#windows) můžete svěřit [svému agentovi](README.md#s-vlastním-agentem).
  Potřebujete Python 3.9 nebo novější a `elan`. Alenka se sestaví místně příkazem `./alenka sestav`.
- **Pro první porovnání** spusťte `./alenka porovnej examples/scenare/osvc.md`. Pro vlastní situaci
  si [založte scénář](doc/podklady.md#začněte-šablonou) mimo složku projektu. Vlastní plány ani výstupy
  nezveřejňujte. [Chybu popište na smyšleném příkladu](CONTRIBUTING.md#jak-nahlásit-chybu).
- **U přiznání fyzických osob za roky 2020 až 2026** Alenka [zkontroluje dopočtené řádky](doc/epo.md#přepočet-bez-scénáře)
  v podporovaném XML nebo potvrzení `.p7s` z EPO. Chybějící dar může odhalit až
  [porovnání s vlastními podklady](doc/epo.md#podané-přiznání).

**Rozsah je pro každou oblast jiný.** V [přehledu](README.md#co-model-pokrývá) najdete dostupné výpočty
i omezení podle roku. Lean ověřuje vlastnosti modelu. Správnost podkladů a použitelnost pravidel na svůj případ
posuďte zvlášť. [Kdy se na výsledek mohu spolehnout?](doc/spolehlivost.md)

**Nejnovější roky ještě nejsou celé ověřené.** [Přehled ověření podle roku](doc/overeni.md#pokrytí-podle-roku)

- **Rok 2026.** Přiznání jsme na smyšlených příkladech porovnali s EPO. Pojistné OSVČ s přehledy pro ČSSZ
  a zdravotní pojišťovny ještě ne.
- **Rok 2027.** Počítáme s vyhlášenými parametry a novými slevami [na studenta a školkovné](doc/vstup/rodina.md#rok-2027)
  i [na evidenci tržeb](doc/vstup/prijmy.md#sleva-na-evidenci-tržeb). Roční přiznání ani přehledy pro pojišťovny za tento
  rok ale ještě nevyšly. Alenka je proto nepřipraví a výsledky jsme s nimi porovnat nemohli.
  U slevy zaměstnavatele na pojistném se [hodinový limit](doc/vstup/prijmy.md#slevy-na-sociálním-pojistném)
  liší od údaje na webu ČSSZ. [Další omezení pro rok 2027](doc/hranice-modelu.md#rok-2027)

Při [aktualizaci](doc/rychly-start.md#aktualizace) z dřívějšího vývoje přejděte na příkaz `./alenka`
a model sestavte znovu. [Zápis scénářů](doc/scenare.md#verze-zápisu) zůstává ve verzi 1.
Změny před prvním vydáním najdete v [původním deníku](https://github.com/darwin/lean-cz-taxes/blob/c42345a0ac255ec9be61c104832e09bd394d6603/CHANGELOG.md).
