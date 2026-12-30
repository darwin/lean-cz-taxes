# Příspěvek na spoření při více vztazích u zaměstnavatele

[Výkladové otázky](../otazky.md) · Otázka 23 · Otevřeno · `otazka_sporeni_vice_vztahu`

Povinný příspěvek [podle § 3 zákona č. 324/2025 Sb.](../../sources/esbirka/sb-2025-324/2026-01-01.md#-3) náleží, když zaměstnanec v měsíci odpracoval aspoň tři směny
rizikové práce. Zákon neříká, jak postupovat, má-li u téhož zaměstnavatele dva pracovní vztahy.

1. Sčítají se směny i základy za celého zaměstnance? Svědčí pro to, že § 3 mluví o zaměstnanci a jeho vyměřovacím
   základu, ne o jednotlivém zaměstnání. Právo se také oznamuje zaměstnavateli jen jednou (§ 4).
2. Nebo se každý vztah posuzuje samostatně? Zákon č. 589/1992 Sb., ze kterého pojem základu pochází, přitom u vyšší
   sazby dělí základ „v témže zaměstnání“ (§ 5a odst. 2).

Model používá první čtení. Rozdíl nastane, když jsou tři směny splněné až v součtu nebo když je samostatně splní jen
jeden ze vztahů. Splní-li je oba, liší se příspěvek nejvýš o korunu kvůli zaokrouhlení. Samostatné posouzení tedy
zaměstnanci nikdy nepřidá víc než korunu, [dokazuje Lean](../../model/CzViews/SporeniNaStari/PovinnyPrispevek.lean) (`each_le`).
[Metodika MPSV](https://mpsv.gov.cz/povinne-sporeni-pro-vybrane-rizikove-profese) tento případ neřeší (ověřeno
24. 12. 2026). Zbývá doložit postup úřadu.
