# První vlastní výpočet

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Zjistíte, kolik živnostníkovi zbude ze zakázky za 200 000 Kč navíc. Použijete syntetický
[příklad OSVČ](../examples/scenare/osvc.md). Otevřete terminál v kořeni projektu, kde leží `berne`.
Samotné `./berne` ukáže první kroky. Pokud už máte funkční instalaci, přejděte k
[porovnání variant](#1-porovnejte-tři-varianty).

## Instalace

Máte-li balíček pro svůj počítač, použijte [hotový model](#hotový-model).
Pro sestavení potřebujete Lean 4 s nástrojem Lake a Python 3.9 nebo novější. Python používá pouze standardní
knihovnu. Správnou verzi Leanu vybere `elan` podle [lean-toolchain](../model/lean-toolchain).

- **macOS s Homebrew** dovoluje nainstalovat obojí příkazem `brew install elan-init python`.
  [Balíček elan-init](https://formulae.brew.sh/formula/elan-init)
- **Ubuntu 24.04** vyžaduje `sudo apt install python3 git curl` a [instalaci elanu](https://lean-lang.org/install/manual/).
  V Bashi pak načtěte prostředí příkazem `source "$HOME/.elan/env"`.

```bash
./berne sestav
./berne diagnostika
./berne over examples/scenare/osvc.md
```

Příkaz `sestav` spustí Lake v adresáři [model/](../model/README.md). Při prvním spuštění může `elan`
stáhnout potřebnou verzi Leanu. Příkaz `diagnostika` zkontroluje verzi Pythonu, dostupnost nástrojů Lean a Lake
a shodu programu se zdroji. Při shodě sestaví zkušební doklad s citacemi. Nic neinstaluje.
Příkaz `./berne --version` ukáže verzi projektu, revizi zdrojů a začátek otisku programu `berne-model`.
Funguje i před sestavením.

U ukázky OSVČ má `over` potvrdit rok 2026 a tři varianty.
První příkaz `verze 1` v souboru určuje [zápis scénáře](scenare.md#verze-zápisu).
Při změně roku nebo přidání varianty jej ponechte beze změny.
[Zobrazení v terminálu](scenare.md#výstup-v-terminálu) můžete upravit volbami `--no-color` nebo `--plain`.
Při dalších úpravách scénáře stačí spouštět `berne`. Po změně zdrojů Leanu zopakujte `./berne sestav`.
V terminálu si můžete zapnout [doplňování příkazů](#doplňování-příkazů).

## 1. Porovnejte tři varianty

<!-- overit -->
```bash
./berne porovnej examples/scenare/osvc.md
```

První srovnání mění způsob uplatnění výdajů. Při stejných tržbách a nákladech vycházejí
skutečné výdaje o **31 896 Kč** lépe. Druhé srovnání předpokládá první pásmo paušálního
režimu už od ledna. [Co jsme o živnostníkovi předpokládali](pribehy.md)

Celé částky zobrazí `./berne spocitej examples/scenare/osvc.md`.

![Terminál s roční daní, oběma pojistnými, odvody a čistým tokem](obrazky/terminal.png)

## 2. Uložte vlastní kopii

Pokračujeme s vyplněnou ukázkou. Pro vlastní údaje můžete kdykoli spustit
[`./berne zaloz`](podklady.md#začněte-šablonou) a získat scénář s otazníky.

Vytvořte si soukromou složku mimo projekt. Pokud v ní soubor `plan.md` už máte,
vyberte jiné jméno. Příkaz `cp -n` existující soubor zachová.

```bash
mkdir -p ~/moje-dane/2026
cp -n examples/scenare/osvc.md ~/moje-dane/2026/plan.md
```

V textovém editoru otevřete **novou kopii**. Na konec přidejte celý následující úsek
včetně řádků se třemi zpětnými apostrofy.

<!-- pridat: examples/scenare/osvc.md -->
````markdown
## Co mi zbude z další zakázky?

Zákazník mi letos zaplatí dalších 200 tisíc. Výdaje se nezmění.

```berne
varianta "Další zakázka" z "Skutečné výdaje"
    osvc.zivnost = 1 700 000 Kč
    tok.prijato = 1 700 000 Kč
```
````

Zadáváte **nové roční součty**. Pole `osvc.zivnost` určuje příjmy pro výpočet daně,
`tok.prijato` peníze, které skutečně přišly. Ostatní údaje se převezmou z varianty
„Skutečné výdaje“. Původní tři varianty zůstanou beze změny.

## 3. Ověřte změnu

```bash
./berne over ~/moje-dane/2026/plan.md
./berne porovnej ~/moje-dane/2026/plan.md
```

Kontrola teď ohlásí čtyři varianty. V posledním řádku tabulky jsou změny v Kč
proti variantě „Skutečné výdaje“. Na úzkém terminálu zůstane vidět rozdíl čistého toku.

<!-- vysledek: zakazka -->
```text
Varianta         Proti variantě   Δ odvody  Δ čistý tok
───────────────────────────────────────────────────────
Skutečné výdaje  Výdajový paušál   −31 896      +31 896
První pásmo      Výdajový paušál   −86 092      +86 092
Další zakázka    Skutečné výdaje   +69 706     +130 294
```

Z dalších 200 000 Kč tedy po zvýšení odvodů o 69 706 Kč zbude **130 294 Kč navíc**.
Pokud se částka liší, ověřte přes `./berne ukaz ~/moje-dane/2026/plan.md`, odkud se převzaly
příjmy a výdaje. Volba `--detail` zobrazí u `porovnej` změny jednotlivých polí a u `spocitej` mezivýsledky.

## Hotový model

Na počítači s Leanem můžete vytvořit místní balíček pro stejný operační systém a architekturu.
Z kořene projektu spusťte `just package-model ~/berne-model.tar.gz`. Příkaz vypíše platformu a SHA-256 archivu.
Pro opakování zvolte nový název. Balíček obsahuje jen spustitelný program a záznam o sestavení.

Na cílovém počítači potřebujete stejnou verzi projektu včetně textů předpisů, Python 3.9 nebo novější
a kompatibilní systémové knihovny. Použijte vlastní balíček nebo balíček z důvěryhodného zdroje.
Před rozbalením ověřte otisk proti původnímu výpisu. Například na macOS použijte
`shasum -a 256 ~/berne-model.tar.gz`, na Ubuntu `sha256sum ~/berne-model.tar.gz`.

V kořeni projektu bez dosavadního sestavení spusťte následující příkazy. Přepínač `-k` chrání
existující soubory před přepsáním.

```bash
tar -xzkf ~/berne-model.tar.gz model/.lake/build/bin/berne-model model/.lake/build/berne-model.build.json
./berne diagnostika
./berne over examples/scenare/osvc.md
```

Při shodě programu a zdrojů můžete počítat i bez Leanu. Při změně zdrojů Leanu nebo
[katalogu polí](gramatika/katalog-v1.json) přeneste aktuální sestavení nebo spusťte `./berne sestav`
na stroji s Leanem. Stejný příkaz obnoví záznam po přímém `lake build`.
[Jak kontrola funguje](rozhodnuti/0031-2026-12-20-sestaveny-model.md)

## Doplňování příkazů

Pro aktuální terminál stačí načíst skript z kořene projektu. Vyberte řádek podle shellu.

| Shell | Příkaz |
| --- | --- |
| fish | `./berne doplnovani fish \| source` |
| zsh se zapnutým doplňováním (`compinit`) | `source <(./berne doplnovani zsh)` |
| Bash | `eval "$(./berne doplnovani bash)"` |

Skript nabízí [české a anglické názvy](prikazy.md) pro `berne` i původní `cz-tax`.
Po `./berne spocitej examples/scenare/osvc.md --ucel dop` stiskněte Tab. Shell doplní `doplatek`.
Podobně `./berne zaloz --sablona zam` doplní název šablony `zamestnani`. Soubory doplňuje shell.

## Další kroky

Pro úplnou [kontrolu projektu](overeni.md) příkazem `just check` potřebují vývojáři navíc Bash,
[just](https://just.systems/man/en/packages.html) a [rumdl ve verzi projektu](vyvoj.md#kontrola-markdownu).

[Jak číst výsledky](vystup.md) · [Jak psát vlastní scénáře](scenare.md) ·
[Příběh jedné korekce](halere.md) · [Další návody](README.md)
