# [backlog_oecd_rok_2026] Srovnání s OECD za rok příjmů 2026

- Publikace *Taxing Wages 2026* z 22. 4. 2026 uvádí české výpočty za rok 2025 a je poslední vydanou. Rok příjmů 2026 přinese vydání z roku 2027, podle dosavadního rytmu na jaře. [Srovnání za rok 2025](../doc/overeni.md#hromadné-srovnání-mezd-s-oecd)
- Po vydání stáhnout rozklad mezd i tabulky domácností za rok 2026 a spustit `compare_oecd.py` s rokem 2026 ve stejném rozsahu jako pro rok 2025: daň, pojistné zaměstnance a zaměstnavatele, čistá mzda, náklad práce a osm domácností. Skript dnes rok 2025 předpokládá napevno.
- Všech 804 bodů a osm domácností se musí vejít do mezí, které skript odvozuje ze zaokrouhlení. Výsledek a zjištěné rozsahy doplnit do `doc/overeni.md`.
- Zdroj položky je návrh Claude Fable 5.2 z 11. 12. 2026. Odhad pracnosti je malý po zveřejnění. [Rozklad mezd OECD](https://sdmx.oecd.org/public/rest/v1/data/OECD.CTP.TPS,DSD_TAX_WAGES_DECOMP@DF_TW_DECOMP,2.1/CZE.GWE+IT_CG.XDC....A?startPeriod=2026&endPeriod=2026&format=csvfilewithlabels)
