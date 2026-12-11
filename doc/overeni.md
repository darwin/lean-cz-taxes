# Jak se model ověřuje

Příkaz `just check` sestaví model a spustí všechny kontroly popsané níže kromě srovnání s OECD a s Lexifinou, která se spouštějí samostatně.

## Věty

`lake build` ověří jádrem Leanu všechny věty modelu. Jejich přehled s konkrétními částkami uvádí [Co model počítá a dokazuje](vysledky.md).

## Citace

Příkaz `just check` ověří každý úryvek z modulů `Quotes.lean` proti příslušnému uzlu znění v `sources/esbirka/` a vypíše počet citací, pokrytých deklarací a číselných hodnot. Každá citace nese druh: opora pravidla, podmínka přenesená na vstup, nebo ustanovení mimo model. Počítající deklarace musí mít aspoň jednu oporu a výpis uvádí počty podle druhu. Ke každé číselné konstantě patří alespoň jeden úryvek s jedinou číselnou hodnotou. Kontrola ji rozpozná jako částku v Kč, procento, násobek, díl (dvanáctinu) nebo desetinné číslo. Průměrná mzda a hranice sazby a bonusu se z takto ověřených konstant počítají.

Jak se znění vybírají pro jednotlivá období, popisuje [Zdroj dat](vyvoj.md#zdroj-dat).

## Porovnání s formuláři

Syntetické případy v [`examples/formulare/`](../examples/formulare/) obsahují řádky, které dopočítaly elektronické přiznání EPO a přehled pro ČSSZ. `just check` je porovná s výpočtem modelu řádek po řádku a každý rozdíl musí mít zapsaný důvod.

Dne 9. 12. 2026 jsme porovnali model s živými formuláři za **období 2025**. Finanční správa už vydala přiznání za rok 2026 a jeho pokyny. PDF tiskopis 25 5405 vzor 30 řádky nedopočítává. Elektronické přiznání DPFDP7 v této verzi připouští pouze roky 2024 a 2025. Nejnovější dostupný roční přehled ePortálu ČSSZ byl za rok 2025. U všech osmi záznamů dnes porovnáváme stejný rok příjmů a zachováváme hodnoty, které formulář při ověření ukázal. [Tiskopisy FS pro rok 2026](https://financnisprava.gov.cz/cs/dane/danove-tiskopisy?rok=2026), [struktura EPO](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7), [přehled ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025)

- Dvě zadání téže mzdy a daru ukazují, co způsobí posun řádku 46 o korunu. Třetí případ ověřuje i § 8 a vyúčtování paušálních záloh. Při dani 675 Kč a zaplacené daňové části 1 200 Kč ukázalo EPO na řádku 91 částku −525 Kč. [Příklady darů](../examples/formulare/dpfdp7.json), [příklad vypořádání](../examples/formulare/dpfdp7-pausal.json)
- Pět běhů přehledu ČSSZ zachycuje celoroční hlavní i vedlejší činnost. Při základu 373 953 Kč ukázal formulář vyměřovací základ 205 675 Kč a pojistné 60 058 Kč, shodně s modelem. Další příklady zachycují obě strany hranice účasti pro každý rok. Rozhodná částka je 111 736 Kč pro rok 2025 a 117 521 Kč pro rok 2026. Při výpočtu za rok 2025 souhlasí všechny porovnávané řádky ČSSZ. [Řádky přehledu](../examples/formulare/cssz-osvc.json), [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)

`just check` spustí každý případ přes `dpfo` s rokem uvedeným v záznamu. K testům jsme přidali řešené příklady a dvanáct zveřejněných hranic ČSSZ. Samostatně lze spustit srovnání s 804 mzdovými scénáři OECD. [Testovací data a postup pro rok 2025](overeni-2025.md)

### Formát záznamu

| Pole | Význam |
| --- | --- |
| `formular` | Název formuláře, označení a verze jeho struktury a adresa. |
| `radky` | Řádky formuláře podle čísla. `model` je název řádku tabulky `dpfo`, se kterým se hodnota porovnává. Řádky bez něj se jen uchovávají. |
| `priklady[].varianta` | Syntetický vstup ve [formátu variant](vstup.md). |
| `priklady[].obdobi`, `overeno` | Zdaňovací období nastavené ve formuláři a den, kdy byl formulář vyplněn. |
| `priklady[].obdobiModelu`, `srovnatelnost` | Rok, za který počítá model. Liší-li se od období formuláře, `srovnatelnost` uvádí, proč lze příklad přesto porovnat. |
| `priklady[].zadano` | Řádky zapsané do prázdného formuláře. |
| `priklady[].hodnoty` | Všechny odečtené řádky. Kromě zadaných je dopočítal formulář. |
| `priklady[].odchylky` | Hodnoty modelu na řádcích, kde se od formuláře liší (`model`), a důvod rozdílu (`duvod`). |

Kontrola neprojde, pokud se porovnávaný řádek liší bez zapsané odchylky nebo pokud zapsaná odchylka už neplatí.
První dva příklady zachycují dar nad 30% stropem při mzdě 300 142 Kč. Formulář strop nepočítá a řádek 46 přijme
v celých Kč tak, jak ho poplatník zapíše. S 90 043 Kč vyjde daň stejně jako v modelu, s 90 042 Kč o 15 Kč vyšší
([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

## Porovnání s Lexifinou

Příkaz `python3 -B tools/compare_lexifina.py ../lean-tax-models` porovná syntetické případy roku 2026 s českým modelem Lexifiny. U mzdy, OSVČ, paušálních pásem a prodejů akcií kontroluje odpovídající částky v obou programech. [Získání porovnávané revize, výsledky a příčiny rozdílů](lexifina.md)
