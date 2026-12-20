# [backlog_dnv_predmet] Rozhodný stav nemovitostí a určení poplatníka

[Prodej nemovitosti v DPFO](../model/CzLaw/Zdp/Dpfo/RealEstate.lean) řeší příjem z převodu. Pro roční daň z vlastnictví přidat podle [návodu k předpisu](../doc/vyvoj.md#jak-přidat-další-předpis) znění
[zákona č. 338/1992 Sb.](https://e-sbirka.gov.cz/sb/1992/338) a samostatné téma v `CzLaw`.

- Ze stavu k rozhodnému dni podle § 12c a údajů o užívání určit předmět daně a poplatníka podle § 2, § 3, § 7 a § 8.
  Rozlišit pozemek, stavbu a jednotku, podíly i zvláštní postavení uživatele či nájemce.
- Popsat vstup pro více nemovitostí, katastrální území, výměry a změny vlastnictví. Chybějící údaje odlišit od věci mimo
  předmět daně.
- Ověřit převod před koncem roku a po něm, zápis do katastru s odlišným dnem právních účinků a jednotku s přilehlým
  pozemkem. V ukázkách používat syntetické údaje.
