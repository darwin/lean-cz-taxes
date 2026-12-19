# [backlog_dpfo_derivaty] Roční součet zdanitelných obchodů s deriváty

Dnes [výsledek chybí](../doc/hranice-modelu.md#ostatní-příjmy-a-osvobození). Investor, který už má doložené
roční příjmy a výdaje jednoho druhu, chce vědět, jak změní základ § 10 a celou roční daň. Úprava zasáhne
[model DPFO](../CzLaw/Zdp/Dpfo/Model.lean), vstup, doklad a kontroly hrubých příjmů. Výpis brokera nepotřebuje.

## Návrh pro roky 2025–2027

- Přidat volitelný objekt `ostatni.derivaty` s povinnými `prijmy` a `vydaje` v Kč na haléře.
  Obě hodnoty jsou nezáporné roční úhrny před omezením ztráty. Vynechání objektu zachová staré scénáře.
  Chybějící částku uvnitř objektu nelze zaměnit za potvrzenou nulu.
- Vstup potvrzuje soukromé obchody českého rezidenta, jeden samostatný druh v § 10, rok, již posouzené
  osvobození a přiřazení prokazatelných výdajů ke zdanitelným příjmům. Vyloučit zaměstnanecké opce.
  Dokud není potvrzen druh, rok nebo osvobození, upozornit na [otázku 17](../doc/otazky.md#17-deriváty-v--10).
  Model nebude sám přidělovat písmeno § 10 odst. 1 ani uplatňovat limit 50 000 Kč.
- Podle [§ 10 odst. 4](../sources/esbirka/sb-1992-586/2026-08-01.md#-10) přičíst k `partial10` jen
  `max(prijmy − vydaje, 0)`. Do `otherTaxableIncome` zahrnout zdanitelné příjmy před výdaji.
  Prověřit povinnost podat přiznání, paušální režim, § 38b, vyloučení § 10 ze záloh a návaznost let.
  Samotný zahraniční broker nezakládá nárok na zápočet.
- Citovat omezení ztráty jako `.rule`, převzaté podmínky jako `.input`. Ověřit každé dotčené znění včetně
  změny písm. q) od roku 2026 a vyznačit výklad v dokladu. Uvést příjmy, výdaje, neuplatněný rozdíl
  a příspěvek k základu. V [návodu EPO](../doc/epo.md#co-přenášíme) za roky 2025 a 2026 ponechat
  rozpis přílohy 2 k ručnímu doplnění bez domyšleného kódu.

## Ověření

1. V Leanu dokázat nezápornost příspěvku a jeho nezávislost na výsledku cenných papírů a kryptoaktiv.
   Vyzkoušet nulu, rovnost, rozdíl jednoho haléře oběma směry a souběh zisku 500 000 Kč
   se ztrátou 200 000 Kč z akcií. V tomto případě musí být dílčí základ § 10 celých 500 000 Kč.
   Opačné pořadí zisků a ztrát ověřit i s kryptem. Starší scénáře bez objektu přepočítat beze změny.
2. V [podzimním klíči KDP](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/1490edc-e722-4cdc-8834-44b70a7eb81)
   ověřit část třetí, tabulku 8, položku 7 za rok 2025. Zachovat příjem 150 000 Kč a výdaje 160 000 Kč.
   Přesunout z [`mimoModel`](../validation/priklady/kdp-zkousky-2025-podzim.json) jen doložené hodnoty.
   Nulový příspěvek k základu testovat zvlášť jako důsledek pravidla. Klíč neuvádí typ kontraktu.
3. Aktualizovat katalog, příklady, hranice, skill a [zkoušku investora](../tests/zkousky/zadani/22.md)
   zopakovat v novém běhu. Agent musí rozlišit hotový úhrn a výpis vyžadující
   [posouzení obchodů](backlog_dpfo_derivaty_vyklady.md). Zachovat původní záznam zkoušky.
