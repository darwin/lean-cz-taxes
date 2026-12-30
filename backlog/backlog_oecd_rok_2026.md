# Srovnání s OECD za rok příjmů 2026

[Backlog](../BACKLOG.md) · Sledovat · `backlog_oecd_rok_2026`

- Publikace *Taxing Wages 2026* z 22. 4. 2026 uvádí české výpočty za rok 2025 a je poslední vydanou. Rok příjmů 2026
  přinese vydání z roku 2027, podle dosavadního rytmu na jaře. [Srovnání za rok 2025](../doc/overeni.md#hromadné-srovnání-mezd-s-oecd)
- Dne 12. 12. 2026 odpověděly [rozklad mezd](https://sdmx.oecd.org/public/rest/v1/data/OECD.CTP.TPS,DSD_TAX_WAGES_DECOMP@DF_TW_DECOMP,2.1/CZE..XDC....A?startPeriod=2026&endPeriod=2026&format=csvfilewithlabels) i [tabulky domácností](https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_WAGES_COU@DF_TW_COU,/CZE.........?startPeriod=2026&dimensionAtObservation=AllDimensions&format=csvfilewithlabels) pro rok 2026 hlášením `NoRecordsFound`. Kontrolní
  běh za rok 2025 prošel v plném rozsahu.
- Po vydání stáhnout oba soubory a spustit
  `python3 -B tools/compare_oecd.py --rok 2026 rozklad.csv --domacnosti domacnosti.csv`. Skript kontroluje daň, pojistné
  zaměstnance a zaměstnavatele, čistou mzdu a náklad práce. Zkontrolovat, že i nejvyšší mzda řady leží pod hranicí vyšší
  sazby. Meze zaokrouhlení předpokládají základní sazbu.
- Všech 804 bodů a osm domácností se musí vejít do mezí, které skript odvozuje ze zaokrouhlení. Výsledek a zjištěné
  rozsahy doplnit do `doc/overeni.md`.
- Zdroj položky je návrh Claude Fable 5.2 z 11. 12. 2026. Odhad pracnosti je malý po zveřejnění. [Rozklad mezd OECD](https://sdmx.oecd.org/public/rest/v1/data/OECD.CTP.TPS,DSD_TAX_WAGES_DECOMP@DF_TW_DECOMP,2.1/CZE.GWE+IT_CG.XDC....A?startPeriod=2026&endPeriod=2026&format=csvfilewithlabels)
