# Celé koruny u zahraničního zápočtu

[Výkladové otázky](../otazky.md) · Otázka 16 · Otevřeno · `otazka_dpfo_zapocet_koruny`

[§ 38 ZDP](../../sources/esbirka/sb-1992-586/2026-08-01.md#-38) upravuje volbu kurzu.
[§ 146 odst. 3 daňového řádu](../../sources/esbirka/sb-2009-280/2026-01-01.md#-146) stanoví pro výsledek přepočtu
měny dvě desetinná místa a zakazuje postupné zaokrouhlování. Odstavec 1 zaokrouhluje daň nahoru.
Z toho nelze bez dalšího odvodit stejný postup pro příjem, výdaje ani pro částku zaplacenou jinému státu.

Pokyny k příloze č. 3 za [rok 2025, vzor 21](https://financnisprava.gov.cz/assets/tiskopisy/5405-P3_21.pdf#page=2)
a [rok 2026, vzor 22](https://financnisprava.gov.cz/assets/tiskopisy/5405-P3_22.pdf#page=2) vyžadují celé Kč.
U řádků 321 až 323 neuvádějí směr zaokrouhlení ani příklad přechodu z haléřů na koruny (ověřeno 20. 12. 2026).
Ověřit také, zda se celá částka podle [§ 38f odst. 3](../../sources/esbirka/sb-1992-586/2026-08-01.md#-38f) určí
z rozdílu, nebo z již celokorunových úhrnů příjmů a výdajů. Obojí může dát jiný výsledek.

Model umí [porovnat směry i pořadí odpočtu výdajů](../vstup/prijmy.md#částky-po-přepočtu-měny).
Pro jeden výpočet vyžadujeme [potvrzené částky v celých Kč](../rozhodnuti/0028-2026-12-20-zapocet.md).
K rozhodnutí potřebujeme metodiku nebo úřední příklad s původní měnou, kurzem a výslednými řádky.
Korekce řádků 324 a 325 v `CzFixes` řeší až následující krok.
