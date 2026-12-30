# Kurzy ČNB a jednotný kurz u výpisu brokera

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_kurzy_cnb`

Ve [výpisu brokera](../doc/vstup/prijmy.md#výpis-brokera) musí být kurz u každé výplaty, prodeje, nákupu i poplatku. Model ověří jen to, že se kurz téže měny
za stejný den nebo rok neliší. Kdo chce porovnat denní a jednotný kurz, připravuje tabulky dvakrát.

## Rozsah

- Vynechaný kurz doplnit podle měny, dne a zvolené `metodaKurzu`. Zadaný kurz zachovat a ohlásit, když se od vyhlášeného
  liší.
- **Denní kurz** převzít z [kurzovního lístku ČNB](https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/kurzy-devizoveho-trhu/). O víkendu a ve svátek platí poslední vyhlášený kurz, na Nový rok
  tedy ten z předchozího roku. U měn mimo lístek postupovat podle [§ 38 odst. 6 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38), nebo kurz dál vyžadovat.
- **Jednotný kurz** spočítat podle § 38 odst. 7 ZDP jako průměr kurzů z posledních dnů měsíců. Zaokrouhlení průměru tam
  zákon neuvádí, doložit ho proto vyhlášenými hodnotami.
- Kurz pro nákupy a poplatky z dřívějších let doplnit i za roky před 2020 a zachovat u nich případnou odlišnou
  `metodaKurzu`.
- Rozhodnout, jestli tabulky verzovat v repozitáři, nebo je stahovat k uživateli. Ověřit podmínky ČNB pro další užití
  dat a popsat doplnění dalšího roku. Samotný výpočet má běžet bez sítě a doklad má uvést použitý kurz i den, ke kterému
  byl vyhlášen.
- Posoudit stejnou tabulku i pro [kontrakty](../doc/kontrakty.md) a [doklady DPH v cizí měně](../doc/dph.md#cizí-měna-více-plateb-a-dlouhé-služby).

## Ověření

- Jednotné kurzy všech měn porovnat s pokyny Finanční správy za roky [2021](https://www.mfcr.cz/assets/cs/media/Financni-zpravodaj_2022-c-01.pdf), [2024](https://www.mfcr.cz/assets/attachments/2025-01-21_Financni-zpravodaj-cislo-4-2025.pdf) a [2025](https://www.mfcr.cz/assets/attachments/2026-01-14_Financni-zpravodaj-cislo-2-2026.pdf).
- Vyzkoušet víkend, Vánoce, Nový rok a měnu kotovanou po 100 jednotkách. Turecká lira změnila počet jednotek v roce
  2024, ruský rubl z lístku během roku 2022 zmizel.
- Výpis se zadanými kurzy musí dát stejný výsledek jako dosud. U výpisu bez kurzů má k porovnání obou metod stačit změna
  jediného pole.
