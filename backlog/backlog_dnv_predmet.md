# Poplatník a předmět daně z nemovitých věcí

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dnv_predmet`

[Evidence nemovitostí](../doc/nemovitosti.md) předpokládá, že zadané věci dani podléhají a daň platí vlastník. Zbývá
určit výjimky podle [§ 2, § 3, § 7 a § 8 zákona č. 338/1992 Sb.](https://e-sbirka.gov.cz/sb/1992/338).

- Rozlišit, kdy je poplatníkem nájemce, pachtýř, stavebník nebo uživatel, a kdy fond.
- Vyřadit pozemky pod bytovým domem, vodní plochy a lesy, které předmětem daně nejsou, a uvést důvod v `mimoListy`.
- Ověřit pozemek evidovaný zjednodušeným způsobem, právo stavby a jednotku s přilehlým pozemkem.
