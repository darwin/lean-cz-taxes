# [backlog_dpfo_udalosti] Události z výpisu brokera jako podklad ročních součtů

Souhrnná pole cenných papírů, kapitálových příjmů a `zapocetZahranicniDane` dnes skládá uživatel z výpisu sám.
[Návod pro EPO](../doc/epo.md#co-přenášíme) nechává rozpis § 10, zahraničních zápočtů a samostatného základu
na ruční doplnění.

- Zavést úzký seznam událostí s dnem, druhem, státem, měnou, částkou, kurzem a částkou v Kč. Načítat ho i z CSV
  po vzoru [dokladů DPH](../doc/dph.md#doklady-z-csv). Formáty výpisů jednotlivých brokerů do modelu nepatří.
- Přepočet ověřit stejně jako u [zahraničních plateb propojeného plánu](../CzTax/Linked/International.lean):
  potvrzená částka v Kč musí odpovídat kurzu. Volbu kurzu podle
  [§ 38](../sources/esbirka/sb-1992-586/2026-08-01.md#-38) potvrzuje vstup.
- Ze seznamu odvodit pole `cp…`, `kapital…` a položky `zapocetZahranicniDane` po státech. U každého součtu
  zachovat původ. Seznam a ručně zadaný součet téhož pole se vylučují.
- Na syntetickém výpisu s dividendami ze dvou států, prodejem akcií a sraženou daní ověřit shodu s ručně zadanými
  součty a s návrhem pro EPO. Navázat na [zaokrouhlení přepočtených částek](backlog_dpfo_zapocet_zaokrouhleni.md).
