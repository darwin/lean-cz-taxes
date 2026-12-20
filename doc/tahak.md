# Tahák pro scénáře

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Podrobný zápis](scenare.md) · [Pole vstupu](vstup.md) ·
[Gramatika a katalog](gramatika/v1.md) · [Příkazy a volby](prikazy.md)

## Jedna otázka a dvě varianty

Uložte následující text jako `plan.md` mimo repozitář. Příkazy patří do bloků `dane`.
Text okolo nich může vysvětlovat, proč jste se rozhodli právě takhle.

<!-- overit -->
````markdown
# Co změní potvrzený dar?

```dane
verze 1
rok 2026
varianta Bez daru
    zamestnani = 600 000
    platbyDane.srazeneZalohy = 60 000 Kč zdroj Potvrzení od zaměstnavatele

varianta S darem z Bez daru
    odpocty.dary = 12 000 zdroj Potvrzení spolku potvrzeno 8.1.2027
```
````

V kořeni projektu spusťte oba příkazy. Cestu přizpůsobte umístění souboru.

```bash
./cz-tax run ~/moje-dane/plan.md --ucel doplatek --strict
./cz-tax diff ~/moje-dane/plan.md --ucel doplatek --strict
```

`run` ukáže [saldo daně](vystup.md#proč-přeplatek-nesnižuje-roční-daň) každé varianty.
Kladná částka znamená doplatek, záporná přeplatek. Bez daru vychází přeplatek **840 Kč**,
s darem **2 640 Kč**. Výsledek `diff` je změna salda o **−1 800 Kč**. Přeplatek se tedy zvýšil o 1 800 Kč.

## Zápis v bloku `dane`

| Záměr | Zápis |
| --- | --- |
| [Určit verzi zápisu](scenare.md#verze-zápisu) | `verze 1` jednou na začátku každého souboru včetně podkladů |
| [Přiznat neznámou částku](scenare.md#odhady-a-chybějící-údaje) | `odpocty.uroky = ?` |
| Zapsat známou nulu | `odpocty.uroky = 0 Kč` |
| Označit odhad a jeho původ | `osvc.zivnost = ~1 300 000 Kč zdroj Rozpočet` |
| Přidat poznámku | `osvc.vydaje = pausal # výdaje procentem` |
| [Vypsat členy domácnosti](scenare.md#seznamy-hodnot) | `clenove: jan eva klara` |
| Vybrat leden až červen | `prohlaseniU.atelier: 1..6` |
| Zadat zvýšení mzdy od července | `mzda.jan: 6x60000 6x90000` |
| [Vložit podklad](scenare.md#sdílené-podklady-a-odvozené-varianty) | `pouzij spolecne/rodina.md` |
| Odstranit zděděné pole | `odeber odpocty.dary` |
| [Zahájit řadu let](scenare.md#nezávislé-roky-a-řada-let) | `roky` a na dalším řádku `rok 2026` |
| [Převzít hotovou variantu](scenare.md#převzetí-roční-varianty) | `prevezmi 2026/plan.md variantu Skutečnost` |
| Navázat na předchozí rok | `rok 2027 z 2026` |

[Ruční zápis](scenare.md#ruční-zápis) dovoluje i `ano` a `ne`. Text s významem příznaku, čísla nebo data
uzavřete do uvozovek. V seznamu oddělujte částky s mezerami nebo desetinnou čárkou středníkem.
Vnořený objekt se doplňuje po polích. Seznam se nahrazuje celý.

[Rodina a Ateliér](../examples/scenare/rucne.md) · [Příklad s vloženými podklady](../examples/scenare/domacnost.md) ·
[Příklad přes tři roky](../examples/denik/vyhled.md)

## Který příkaz potřebuji

[Průvodce `./cz-tax init`](podklady.md#začněte-šablonou) založí nový dokument.
Pro práci s ním za `./cz-tax` uveďte příkaz, cestu a případné volby.

| Potřebuji | Příkaz | Užitečná volba |
| --- | --- | --- |
| Najít otazníky a odhady | `pending` | `--varianta "S darem"` |
| Porovnat [výklady](scenare.md#porovnání-výkladů) zápočtu či derivátů | `vyklady` | `--ucel dan --obe-korekce` |
| Ověřit úplnost pro svou otázku | `check` | `--ucel doplatek --strict` |
| Dohledat původ údaje | `show` | `--varianta "S darem"` |
| Vidět roční výpočet nebo rozdíl | `run` nebo `diff` | `--detail` |
| Porovnat [ceny a platby s DPH](dph.md) | `dph` | `--formy --json` |
| Porovnat [oba rodiče](propojene-scenare.md#kdo-uplatní-klárku) | `diff` | `--subjekt rodina --ucel dan --strict` |
| Projít [nabídku výplat](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) | `report` | `--pruzkum "Výplaty" --html > ~/vyplaty.html` |
| Spočítat navazující roky | `years` | `--ucel odvody` |
| Uložit přehled pro prohlížeč | `report` | `--html > ~/prehled.html` |
| Vyplnit [EPO](epo.md) po řádcích | `epo guide` | `--html --out ~/navod.html` |
| Připravit pracovní XML | `epo export` | `--base ~/rozepsane.xml --out ~/nove.xml` |
| Zkontrolovat přiznání | `epo check` | Za scénář doplňte cestu k XML z EPO. |
| Získat vstup nebo doklad | `compile` nebo `run` | `compile` vrací JSON vždy, u `run` přidejte `--json` |

U [evidence DPH](scenare.md#další-výpočty) najdete otazníky přes `pending`, původ údajů přes `show`
a výsledek přes `dph`. S dalšími poli pro srovnání právních forem použijte `dph --formy` místo `show`.
U DPH v propojeném plánu můžete vybrat plátce přes `dph --subjekt ID`.
Příkazy EPO pracují s přiznáním fyzické osoby za rok 2025 nebo 2026.

U DPFO [účel výpočtu](scenare.md#stačí-údaje-pro-moji-otázku) držte stejný u kontroly i výpočtu.
[`--ready`](scenare.md#výběr-ročních-variant) přeskočí roční varianty s otazníkem a při běžném výpočtu
i varianty s nepotvrzenými celými Kč pro zápočet. **Odhady zůstanou zahrnuté.**
