# Tahák pro scénáře

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Podrobný zápis](scenare.md) · [Pole vstupu](vstup.md) ·
[Gramatika a katalog](gramatika/v1.md) · [Příkazy a volby](prikazy.md)

## Jedna otázka a dvě varianty

Uložte následující text jako `plan.md` mimo repozitář. Příkazy patří do bloků `alenka`.
Text okolo nich může vysvětlovat, proč jste se rozhodli právě takhle.

<!-- overit -->
````markdown
# Co změní potvrzený dar?

```alenka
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
./alenka spocitej ~/moje-dane/plan.md --ucel doplatek --striktni
./alenka porovnej ~/moje-dane/plan.md --ucel doplatek --striktni
```

`spocitej` ukáže [saldo daně](vystup.md#proč-přeplatek-nesnižuje-roční-daň) každé varianty.
Kladná částka znamená doplatek, záporná přeplatek. Bez daru vychází přeplatek **840 Kč**,
s darem **2 640 Kč**. Výsledek `porovnej` je změna salda o **−1 800 Kč**. Přeplatek se tedy zvýšil o 1 800 Kč.

## Zápis v bloku `alenka`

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
| [Zvýšit nebo snížit zděděnou hodnotu](scenare.md#změny-proti-základu) | `osvc.zivnost += 200 000 Kč` nebo `osvc.zivnost -= 5 %` |
| Změnit víc polí stejně | `osvc.zivnost, tok.prijato += 200 000 Kč` |
| [Změnit mzdu od července](scenare.md#změny-v-seznamu) | `atelier.mzda.jan[mesic = 7..12] += 5 000 Kč` |
| Změnit řádek zděděného seznamu | `prace.vztahy[platce = 1, mesic = 5].castka = 47 000` |
| Přidat nebo ubrat položky | `osobni.mesiceZtpp +: 7..9` nebo `osobni.mesiceZtpp -: 1` |
| [Spojit změny z více variant](scenare.md#skládání-variant) | `varianta Obojí z Základ + Zakázka + Vyšší mzda` |
| [Vyzkoušet všechny kombinace](scenare.md#průzkum-celých-variant) | `prozkoumej Výhled z Základ` a pod ním `kdyby Zakázka`, `volba "První pásmo" nebo "Druhé pásmo"` nebo `osvc.zivnost = [1200000, 1400000]` |
| [Zahájit řadu let](scenare.md#nezávislé-roky-a-řada-let) | `roky` a na dalším řádku `rok 2026` |
| [Převzít hotovou variantu](scenare.md#převzetí-roční-varianty) | `prevezmi 2026/plan.md variantu Skutečnost` |
| Navázat na předchozí rok | `rok 2027 z 2026` |

[Ruční zápis](scenare.md#ruční-zápis) dovoluje i `ano` a `ne`. Text s významem příznaku, čísla nebo data
uzavřete do uvozovek. V seznamu oddělujte částky s mezerami nebo desetinnou čárkou středníkem.
Vnořený objekt se doplňuje po polích. Seznam zapsaný pomocí `=` nebo `:` se nahrazuje celý.

[Rodina a Ateliér](../examples/scenare/rucne.md) · [Příklad s vloženými podklady](../examples/scenare/domacnost.md) ·
[Příklad přes tři roky](../examples/denik/vyhled.md)

## Který příkaz potřebuji

[Průvodce `./alenka zaloz`](podklady.md#začněte-šablonou) založí nový dokument.
Pro práci s ním za `./alenka` uveďte příkaz, cestu a případné volby.

| Potřebuji | Příkaz | Užitečná volba |
| --- | --- | --- |
| Najít otazníky a odhady | `otazky` | `--varianta "S darem"` |
| Porovnat [výklady](scenare.md#porovnání-výkladů) zápočtu či derivátů | `vyklady` | `--ucel dan --obe-korekce` |
| Ověřit úplnost pro svou otázku | `over` | `--ucel doplatek --striktni` |
| Dohledat původ údaje | `ukaz` | `--varianta "S darem"` |
| Vidět roční výpočet nebo rozdíl | `spocitej` nebo `porovnej` | `--detail` |
| Nechat roční výsledek [potvrdit jádrem Leanu](vystup.md#důkaz-výpočtu) | `dukaz` | `--vystup ~/dukaz.lean` |
| Porovnat [ceny a platby s DPH](dph.md) | `dph` | `--formy --json` |
| Spočítat [daň z nemovitých věcí](nemovitosti.md) | `nemovitosti` | `--json` |
| Opsat [přehled pro zdravotní pojišťovnu](vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu) | `prehled` | `--varianta "Celý rok s minimem"` |
| Porovnat [oba rodiče](propojene-scenare.md#kdo-uplatní-klárku) | `porovnej` | `--subjekt rodina --ucel dan --striktni` |
| Zjistit, [na čem volba závisí](scenare.md#průzkum-celých-variant) | `spocitej` | `--pruzkum "Co mě letos čeká"` |
| Projít [nabídku výplat](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) | `zprava` | `--pruzkum "Výplaty" --html --vystup ~/vyplaty.html` |
| Spočítat navazující roky | `roky` | `--ucel odvody` |
| Uložit přehled pro prohlížeč | `zprava` | `--html --vystup ~/prehled.html` |
| Vyplnit [EPO](epo.md) po řádcích | `epo navod` | `--html --vystup ~/navod.html` |
| Připravit pracovní XML | `epo export` | `--zaklad ~/rozepsane.xml --vystup ~/nove.xml` |
| Zkontrolovat přiznání | `epo over` | Za scénář doplňte cestu k XML nebo [potvrzení P7S](epo.md#podané-přiznání). |
| Přepočítat [podaná přiznání](epo.md#přepočet-bez-scénáře) | `epo prepocitej` | Místo scénáře zadejte jen soubory XML nebo P7S. |
| Získat vstup nebo doklad | `preloz` nebo `spocitej` | `preloz` vrací JSON vždy, u `spocitej` přidejte `--json` |

U [evidence DPH](scenare.md#další-výpočty) slouží k výpočtu `dph`, v propojeném plánu s volbou `--subjekt ID`. Pro EPO vyberte jednu roční
variantu DPFO a [formulář podle roku](prikazy.md#formuláře-epo-podle-roku). [Které příkazy přijme můj scénář](prikazy.md#který-příkaz-přijme-můj-scénář)

U DPFO [účel výpočtu](scenare.md#stačí-údaje-pro-moji-otázku) držte stejný u kontroly i výpočtu.
[`--pripravene`](scenare.md#výběr-ročních-variant) přeskočí roční varianty s otazníkem a při běžném výpočtu
i varianty s nepotvrzenými celými Kč pro zápočet. **Odhady zůstanou zahrnuté.**
