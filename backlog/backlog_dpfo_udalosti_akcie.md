# [backlog_dpfo_udalosti_akcie] Spárované prodeje akcií z výpisu brokera

Navázat na [dividendy a srážky](../doc/vstup/prijmy.md#výpis-brokera). Investor může mít ve stejném výpisu
i prodeje. Pouhá výše prodejní ceny nestačí k určení zisku ani osvobození. Práci navíc představuje
vazba na nákup a převod podkladů do [existujícího seznamu akcií](../doc/vstup/ostatni.md#akcie-podle-data-nabytí).

## Rozsah pro roky 2025–2027

- Přijmout jen již spárované prodeje přímo nabytých soukromých akcií. Každý řádek musí určit prodanou část,
  den a cenu nabytí, den převodu, tržbu, související výdaje a jejich původ. Přepočet nákupu, prodeje
  i poplatků ověřovat odděleně podle doložených kurzů a období. Zachovat přesnost na haléře.
- Sestavit `ostatni.akcie`. Zahrnout všechny potřebné prodeje za rok i od jiných brokerů.
  Odmítnout souběh s ručními `ostatni.akcie` či souhrny `cp…` včetně zděděných.
  Hodnotový a časový test, úhrn tržeb, náklady a základ odvodí existující pravidla
  [§ 4](../sources/esbirka/sb-1992-586/2026-08-01.md#-4) a [§ 10](../sources/esbirka/sb-1992-586/2026-08-01.md#-10).
- Nevybírat pořadí prodaných kusů. Vyřadit z rozsahu přeměny, převody spojené s opcemi, zahraniční srážku
  z prodeje a nepřiřazené náklady. Na takový řádek ukázat a zabránit označení výsledku za úplný.
  Prodej sám nevytvoří položku zahraničního zápočtu.

## Ověření

1. K [příkladu se dvěma státy](../examples/scenare/broker.md) přidat nákup 2. 1. 2026 za 150 000 Kč,
   prodej 8. 7. 2026 za 200 000 Kč a výdaje 1 000 Kč. Příspěvek k § 10 je 49 000 Kč.
   Na ručním vstupu vychází bez korekcí česká daň 68 510 Kč v obou variantách. S korekcemi činí
   68 516 Kč v obecném a 68 510 Kč v samostatném základu. Porovnat Markdown, CSV, původ částek a návod EPO.
2. Ověřit tržby 100 000 a 100 001 Kč, třetí výročí nabytí a den po něm, ztrátový prodej a chybějící
   nákupní cenu. Pokrýt odlišný strop 40 mil. Kč v roce 2025 včetně potřebné hodnoty k 31. 12. 2024.
   Opřít se o [příklady převodů KDP](../validation/priklady/kdp-zkousky-2025-podzim.json) v rozsahu,
   který skutečně dokládají. Pro rok 2027 nevyžadovat neověřenou verzi formuláře.
