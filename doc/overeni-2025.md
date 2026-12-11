# Testovací data pro zdaňovací období 2025

Pro kontrolu na korunu používáme řádky českých formulářů, řešené příklady a zveřejněné hranice účasti na pojištění. OECD poskytuje 804 mzdových scénářů s očekávanou daní pro čtyři typy domácností. Rozhodující je rok příjmů. Například publikace *Taxing Wages 2026* uvádí české výpočty za rok 2025. [Česká kapitola OECD](https://www.oecd.org/en/publications/taxing-wages-2026_3a5169ef-en/full-report/czechia_f8f85811.html)

## Případy v `just check`

| Zdroj | Vstup a očekávaný výsledek |
| --- | --- |
| EPO a ČSSZ | Osm syntetických běhů za rok 2025, tři přiznání a pět přehledů. Porovnáváme 45 hodnot, z toho 38 formuláře dopočítaly. Všech pět přehledů ČSSZ souhlasí. U EPO je sedm odlišných hodnot napříč třemi přiznáními. Všechny vycházejí z odpočtu daru zadaného v celých korunách. [Záznamy včetně vysvětlení](../examples/formulare/) |
| Tabulka ČSSZ | Pro 1 až 12 měsíců vedlejší činnosti uvádí ČSSZ přesné rozhodné částky. Test použije u každé částky příjem o korunu nižší, přesně na hranici a o korunu vyšší. Za celý rok je hranicí 111 736 Kč, za jediný měsíc 9 304 Kč. [Tabulka ČSSZ pro rok 2025](https://www.cssz.gov.cz/documents/20143/3201321/OSVC25%2BRozhodn%C3%A9%2B%C4%8D%C3%A1stky.pdf/7cc1a387-fad8-bec3-520e-8a4a788f61ac) |
| Veterinární univerzita Brno | OSVČ s příjmy 860 000 Kč a skutečnými výdaji 250 000 Kč má po základní slevě daň 60 660 Kč, zdravotní pojistné 41 175 Kč a důchodové pojistné 97 966 Kč. Při zaplacených zdravotních zálohách 31 524 Kč činí doplatek 9 651 Kč. [Řešený příklad, str. 41–42](https://cit.vfu.cz/ekonomika/cviceni/4%20SOCA%20ZDRA%202026%20_studenti%20s%20vysledky.pdf#page=42) |
| ACCA, zkouška TX-CZE | Při roční mzdě 1 200 000 Kč, manželovi bez příjmů a prvním dítěti s průkazem ZTP/P, které v listopadu dovršilo čtyři roky, dosáhnou slevy a zvýhodnění dohromady 61 248 Kč. [Řešení příkladu 2, str. 4](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_d25.pdf#page=4) |
| Koordinační výbor GFŘ a KDP | Lednová tržba z krypta 50 000 Kč podléhá zdanění. Dubnových 80 000 Kč může splnit hodnotový test, i když obě tržby dohromady přesáhly 100 000 Kč. Ve druhé variantě je dubnová tržba 30 000 Kč. [Zápis z 29. 4. 2026, str. 40–41](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=41) |
| Finanční správa | U paušálních záloh lze ověřit všechna tři pásma. Pro DPH jsou zveřejněna konkrétní data překročení obratu a vzniku plátcovství včetně dobrovolné volby dřívějšího dne. [Paušální režim 2025](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok-2025) · [Příklady registrace k DPH, str. 2–3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/11977_25_Informace_ke_zmenam_v_platcovstv2025.pdf#page=3) |

## Hromadné srovnání mezd s OECD

CSV obsahuje 1 608 pozorování za Česko v korunách. Každou hrubou mzdu (`GWE`) lze spojit s daní ústřední vlády (`IT_CG`) podle domácnosti a úrovně výdělku. Jde o čtyři skupiny s jedním výdělkem, jednotlivce a páry, vždy bez dětí nebo se dvěma dětmi. Každá skupina má 201 bodů od 50 do 250 % průměrné mzdy OECD po jednom procentním bodě. V české kapitole je nejmladšímu dítěti šest let. Všechny mzdy této řady leží pod hranicí vyšší sazby. [CSV se všemi vstupy a výsledky](https://sdmx.oecd.org/public/rest/v1/data/OECD.CTP.TPS,DSD_TAX_WAGES_DECOMP@DF_TW_DECOMP,2.1/CZE.GWE+IT_CG.XDC....A?startPeriod=2025&endPeriod=2025&format=csvfilewithlabels) · [Parametry a rovnice pro Česko](https://www.oecd.org/en/publications/taxing-wages-2026_3a5169ef-en/full-report/czechia_f8f85811.html)

Stažené CSV lze porovnat s veřejným CLI.

```bash
python3 tools/compare_oecd.py /cesta/k/taxing-wages-2025.csv
```

Porovnává se daň po slevách snížená o roční bonus na dítě, před rozhodnutím o předepsání malé daně podle § 38b. OECD vykazuje odvedenou daň se záporným znaménkem. Skript převede hrubou mzdu na celé koruny dolů. Model dále zaokrouhlí základ podle § 16 na stovky dolů. Při 15% sazbě tomu odpovídá rozdíl od nuly do necelých 15 Kč. Ve všech 804 případech se výsledek do tohoto rozsahu vešel. Největší rozdíl po zaokrouhlení na haléře byl 14,82 Kč. Například u jednotlivce bez dětí na 100 % průměrné mzdy vychází v OECD daň 56 871,55 Kč a v modelu 56 865 Kč. [Porovnávací skript](../tools/compare_oecd.py)

## Další zdroje pro vytvoření případů

ČSSZ zveřejňuje pro OSVČ 2025 jednu vzorovou datovou větu XML, schéma XSD, popis polí a výpočetní kontroly. Nové kombinace měsíců hlavní a vedlejší činnosti, souběhu se zaměstnáním a slevy pracujícího důchodce lze zaznamenat přímo z přehledu. VZP nabízí formulář pro zdravotní přehled a EPO popisuje strukturu DPFDP7. Pro další záznam v repozitáři se použije syntetický vstup, skutečně zobrazené řádky a verze formuláře. [ČSSZ pro vývojáře](https://www.cssz.gov.cz/definice-e-podani-osvc) · [Přehled ČSSZ 2025](https://eportal.cssz.gov.cz/tiskopis-osvc-2025) · [Formuláře VZP](https://www.vzp.cz/platci/formulare/prehled-o-vysi-danoveho-zakladu-osvc) · [Struktura EPO DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7)
