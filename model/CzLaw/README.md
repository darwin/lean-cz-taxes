# CzLaw – české právo jako spustitelný model

V knihovně `CzLaw` zapisujeme vybraná pravidla českých daní a pojistného jako funkce v Leanu 4.
Stejnou funkci můžeme spustit pro konkrétní vstup a dokázat o ní větu pro všechny vstupy, které splňují
její předpoklady. U každého pravidla lze dohledat ustanovení, ze kterého při výpočtu vycházíme.

Knihovnu lze použít přímo z Leanu. Čtení vstupního JSON a sestavení výsledné tabulky má na starosti
[`CzTax`](../CzTax/README.md). Korekce podle chování úředních formulářů patří do samostatné knihovny
[`CzFixes`](../CzFixes/README.md), takže změna formuláře nevyžaduje změnu právního modelu ani jeho důkazů.

## Od výpočtu k předpisu a důkazu

Kolik doplatí na zdravotním pojištění zaměstnanec s měsíční mzdou 15 000 Kč v roce 2025?
Předpokládáme, že pro něj platí celé měsíční minimum a doplatek hradí sám.

<!-- overit -->
```lean
import CzLaw

open CzLaw.Zdp.Dpfo CzLaw.ZdravotniPojistne.Zamestnanec

#eval (withMinimum p2025 15000 .employee).topUp
#check total_withMinimum
```

Příkaz `#eval` vypíše `783`. Funkce [`withMinimum`](ZdravotniPojistne/Zamestnanec/Model.lean)
vezme minimální mzdu 20 800 Kč z [parametrů roku](Zdp/Dpfo/Params.lean). Z rozdílu 5 800 Kč
vypočte doplatek **783 Kč**.

V [`Quotes.lean`](ZdravotniPojistne/Zamestnanec/Quotes.lean) najdete pod jménem `withMinimum` úryvky
z [§ 3 zákona č. 592/1992 Sb.](../../sources/esbirka/sb-1992-592/2025-01-01.md#-3) včetně údaje, jak je model používá.

| Druh citace | Příklad u doplatku |
| --- | --- |
| `.rule` – pravidlo výpočtu | Z rozdílu základů se počítá doplatek 13,5 %. |
| `.input` – podmínka převzatá ze vstupu | Při zadání mzdy určíme, zda se uplatní minimum. |
| `.excluded` – ustanovení mimo model | Model nekrátí minimum za část měsíce. |

Příkaz `#check` zobrazí znění věty [`total_withMinimum`](ZdravotniPojistne/Zamestnanec/Model.lean).
Ta pro libovolnou mzdu i volbu plátce dokazuje, že součet podílů zaměstnance a zaměstnavatele
zahrnuje pojistné ze skutečné mzdy a právě jeden doplatek.

Lean ověřuje důkazy vůči definicím v modelu. Správnost právního výkladu musí posoudit člověk.
Předpoklady a zjednodušení označujeme v kódu komentářem `-- MODEL:` a popisujeme je v
[hranicích modelu](../../doc/hranice-modelu.md). Sporná místa evidujeme ve [výkladových otázkách](../../doc/otazky.md).

## Kde hledat další pravidla

Adresáře členíme podle předpisu a tématu. Cestě `CzLaw/Zdp/Dpfo/` odpovídá jmenný prostor
`CzLaw.Zdp.Dpfo`. Výpočty hledejte v `Model.lean` a v dalších souborech daného tématu.
Důkazy najdete přímo u funkcí nebo v samostatných modulech.

U DPFO můžete sledovat postup od [vstupů poplatníka](Zdp/Dpfo/Taxpayer.lean) přes
[dílčí základy a ztráty](Zdp/Dpfo/TaxBase.lean) k [odpočtům a dani před slevami](Zdp/Dpfo/IncomeTax.lean).
[Slevy a zvýhodnění](Zdp/Dpfo/Credits.lean) se počítají samostatně. Celý roční výpočet spojuje
[`compute`](Zdp/Dpfo/Model.lean). Zdravotní a sociální pojistné OSVČ přebírají dílčí základ podle § 7
(`partial7`) přímo z `CzLaw.Zdp.Dpfo.TaxBase`.

Věty o ročním výpočtu DPFO spojuje [`Theorems.lean`](Zdp/Dpfo/Theorems.lean). Z
[obecných vlastností](Zdp/Dpfo/Properties.lean) vycházejí důkazy o [příjmu zaměstnance](Zdp/Dpfo/Employee.lean)
a [mezích slev](Zdp/Dpfo/CreditTheorems.lean). [Číselné příklady](Zdp/Dpfo/Examples.lean) potřebují jen výpočet.

U odpisů najdete zvlášť důkazy o [jednom období](Zdp/Odpisy/Annual.lean) a o
[celé době odpisování](Zdp/Odpisy/Duration.lean). Obojí využívá důkaz
[limitu uznaných odpisů vozidla](Zdp/Odpisy/Vehicle.lean).

| Oblast | Témata |
| --- | --- |
| Daň z příjmů | [Fyzické osoby](Zdp/Dpfo/), [paušální režim](Zdp/PausalniRezim/), [právnické osoby](Zdp/Dppo/), [odpisy](Zdp/Odpisy/), [mzdy a dohody](Zdp/Mzdy/) |
| Zdravotní pojistné | [OSVČ](ZdravotniPojistne/Osvc/), [zaměstnanec](ZdravotniPojistne/Zamestnanec/), [osoba bez zdanitelných příjmů](ZdravotniPojistne/Obzp/) |
| Sociální pojistné | [OSVČ](SocialniPojistne/Osvc/), [zaměstnanec](SocialniPojistne/Zamestnanec/) |
| Úrazové pojištění | [Zaměstnavatel](UrazovePojisteni/Zamestnavatel/) |
| Spoření na stáří | [Povinný příspěvek zaměstnavatele](SporeniNaStari/PovinnyPrispevek/) |
| Daň z nemovitých věcí | [Výpočtový list](Dnv/Vypocet/) · [Osvobození](Dnv/Osvobozeni/) · [Přiznání a platby](Dnv/Priznani/) |
| DPH | [Registrace](Dph/Registrace/), [doklady a přiznání](Dph/Tuzemsko/), [krácený a poměrný odpočet](Dph/Kraceni/), [odpočet z majetku, při registraci a jejím zrušení](Dph/Majetek/), [nezaplacené nákupy](Dph/Pohledavky/) a [prodeje](Dph/NedobytnePohledavky/), [přenesení daňové povinnosti](Dph/Preneseni/), [místo plnění](Dph/MistoPlneni/), služby [ze zahraničí](Dph/PrijateSluzby/) a [do zahraničí](Dph/PoskytnuteSluzby/), [zboží přes hranice](Dph/Zbozi/), [prodej spotřebitelům do EU a režim OSS](Dph/JednoSpravniMisto/), [kontrolní hlášení](Dph/KontrolniHlaseni/) |
| Daňový řád | [Zaokrouhlování](DanovyRad/Rounding/), [lhůty](DanovyRad/Deadlines/) |

Společné výpočty s částkami v Kč najdete v [`Basic.lean`](Basic.lean), podobu citací v
[`Quote.lean`](Quote.lean). [`Comparison.lean`](Comparison.lean) porovná dvě neklesající částky pro každou korunu
rozsahu z hodnot v krajích úseků. Kořenový modul [`CzLaw.lean`](../CzLaw.lean) spojuje témata a kontroluje,
že každá deklarace označená `law_rule` má citaci a že toto označení nechybí
[definici, která počítá ustanovení](../../doc/vyvoj.md#jak-přidat-pravidlo).

## Jak knihovnu ověřit

V adresáři `model/` spusťte `lake build CzLaw`. Příkaz sestaví samotnou knihovnu a ověří důkazy.
Ukázku výše můžete uložit do souboru s příponou `.lean` a spustit příkazem `lake env lean <cesta-k-souboru>`.
Příkaz `just check` z kořene repozitáře navíc porovná citace s přiloženými zněními z e-Sbírky a spustí
[testy a porovnání s vnějšími případy](../../doc/overeni.md).

Roční výpočet v příkazu `alenka-model` standardně používá formulářové korekce. Pro běh bez korekcí přidejte
do [vstupního JSON](../../doc/vstup.md#korekce-podle-formulářů) na nejvyšší úroveň `"korekce": "zadne"`.

Při rozšiřování knihovny postupujte podle [návodu k přidání předpisu](../../doc/vyvoj.md#jak-přidat-další-předpis).
