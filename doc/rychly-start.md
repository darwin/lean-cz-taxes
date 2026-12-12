# První vlastní výpočet

Zjistíte, kolik živnostníkovi zbude ze zakázky za 200 000 Kč navíc. Použijete syntetický
[příklad OSVČ](../examples/scenare/osvc.md). Otevřete terminál v kořeni projektu, kde leží `cz-tax`.

## Instalace

Budete potřebovat Lean 4 s nástrojem Lake a Python 3.9 nebo novější. Python používá pouze standardní
knihovnu. Správnou verzi Leanu vybere `elan` podle [lean-toolchain](../lean-toolchain).

- **macOS s Homebrew** dovoluje nainstalovat obojí příkazem `brew install elan-init python`.
  [Balíček elan-init](https://formulae.brew.sh/formula/elan-init)
- **Ubuntu 24.04** vyžaduje `sudo apt install python3 git curl` a [instalaci elanu](https://lean-lang.org/install/manual/).
  Potom otevřete nový terminál a vraťte se do adresáře projektu.

```bash
lake build
./cz-tax check examples/scenare/osvc.md
```

Po prvním sestavení uvidíte `V pořádku. Rok 2026, počet variant 3.`
Při dalších úpravách scénáře stačí spouštět `cz-tax`. Po změně zdrojů Leanu zopakujte `lake build`.
Vývojáři navíc potřebují Bash a [just](https://just.systems/man/en/packages.html) pro úplnou
[kontrolu projektu](overeni.md) příkazem `just check`.

## 1. Porovnejte tři varianty

<!-- overit -->
```bash
./cz-tax diff examples/scenare/osvc.md
```

První srovnání mění způsob uplatnění výdajů. Při stejných tržbách a nákladech vycházejí
skutečné výdaje o **31 896 Kč** lépe. Druhé srovnání předpokládá první pásmo paušálního
režimu už od ledna. [Co jsme o živnostníkovi předpokládali](pribehy.md)

## 2. Uložte vlastní kopii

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

```dane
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
./cz-tax check ~/moje-dane/2026/plan.md
./cz-tax diff ~/moje-dane/2026/plan.md
```

Kontrola teď ohlásí čtyři varianty. Na konci srovnání najdete tento výsledek.

<!-- vysledek: zakazka -->
```text
Další zakázka proti variantě Skutečné výdaje
  osvc.zivnost: 1 500 000 → 1 700 000
  tok.prijato: 1 500 000 → 1 700 000
  rozdíl odvodů 69 706 Kč, rozdíl čistého toku 130 294 Kč
```

Z dalších 200 000 Kč tedy po zvýšení odvodů o 69 706 Kč zbude **130 294 Kč navíc**.
Pokud se částka liší, ověřte přes `./cz-tax show ~/moje-dane/2026/plan.md`, odkud se převzaly
příjmy a výdaje. Příkaz `run` zobrazí i mezivýsledky.

[Jak číst výsledky](vystup.md) · [Jak psát vlastní scénáře](scenare.md) ·
[Příběh jedné korekce](halere.md) · [Další návody](README.md)
