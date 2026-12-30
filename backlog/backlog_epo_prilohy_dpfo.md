# Přílohy 2 až 4 v pracovním XML

[Backlog](../BACKLOG.md) · K posouzení · `backlog_epo_prilohy_dpfo`

U příjmů podle § 10 a u zahraničních příjmů zapíše [export do EPO](../doc/epo.md#co-přenášíme) jen součty v hlavní části přiznání. Druhy příjmů,
jednotlivé státy a samostatný základ doplňuje do příloh uživatel. Když ostatní příjmy po odečtení výdajů nevyjdou na
celé koruny, export XML odmítne. U prodejů [v cizí měně](../doc/vstup/prijmy.md#spárované-prodeje-akcií) je to běžné, ať pocházejí z výpisu, nebo jsou zadané ručně.

## Rozsah

- **Příloha 2.** Každý druh příjmu podle § 10 zapsat zvlášť s označením podle formuláře, příjmy a výdaji. Ke kontrole
  přidat řádky 207 až 209. Označení, které ze vstupu jednoznačně neplyne, a zdroj v zahraničí má potvrdit uživatel.
- **Příloha 3.** Za každý stát v obecném základu zapsat kód, příjmy, výdaje a zaplacenou daň nejvýše do limitu smlouvy.
  Část připadající na § 10 uvést i zvlášť. Ke kontrole přidat řádky 324 až 330 a řádek 58 hlavní části.
- **Příloha 4.** Od roku 2021 zapsat zahraniční příjmy v samostatném základu a daň z nich. Ke kontrole přidat dopočtené
  řádky 406 až 414. Tiskopis za rok 2021 měl o řádek méně.
- **Celé koruny.** Příjmy a výdaje z prodejů nechat potvrdit stejně jako roční úhrny dividend. Příkaz `otazky` má ukázat
  obě sousední částky. [Rozhodnutí 0028](../doc/rozhodnuti/0028-2026-12-20-zapocet.md) pro EPO vyžaduje potvrzené celé částky. Posoudit, jestli je potvrzení nutné i
  tehdy, když směr zaokrouhlení nezmění zaokrouhlený základ, zápočet ani daň.
- Nové řádky přidat do [společné mapy](../doc/rozhodnuti/0015-2026-12-13-pracovni-xml.md) pro návod, export i kontrolu. Navázat na ni má také náhled formuláře a
  [přepočet přiznání](../doc/epo.md#přepočet-bez-scénáře).

Potvrzení o dani zaplacené v zahraničí bude dál přikládat uživatel.

## Ověření

- Hodnoty porovnat s příklady z EPO za roky [2020](../validation/formulare/dpfdp5-prilohy.json), [2021 až 2023](../validation/formulare/dpfdp6-prilohy.json) a [2024 až 2026](../validation/formulare/dpfdp7-prilohy.json).
- Vyzkoušet dva druhy příjmů, z toho jeden ve ztrátě, dva státy, dividendy v samostatném základu a prodej s haléři.
- XML ověřit schématem, nahrát do EPO a spustit přepočet i kontrolu chyb. Vyplněný řádek 40 bez přílohy 2 je podle
  [popisu struktury](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7) kritická chyba. Nic neodesílat.
