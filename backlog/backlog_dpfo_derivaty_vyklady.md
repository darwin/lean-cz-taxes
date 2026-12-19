# [backlog_dpfo_derivaty_vyklady] Opce a futures ve více druzích a obdobích

[Roční součet](backlog_dpfo_derivaty.md) už předpokládá rozhodnutí o druhu, roce a ceně podkladu.
Ze dvou celkových částek nelze tato rozhodnutí zpětně změnit. Před návrhem přepínačů vyřešit
[otázku 17](../doc/otazky.md#17-deriváty-v--10) pro každý případ samostatně.
U každého dohledat aktuální oporu pro roky 2025–2027 a číselný příklad s doloženým vypořádáním.

## Podklady a příklady, které odliší výklady

- **Jeden druh, nebo dva.** Vyžádat úhrny příjmů i výdajů zvlášť za opce a futures. Na zdanitelných
  obchodech s výsledky +100 000 a −40 000 Kč musí jít rozlišit příspěvek 60 000 a 100 000 Kč.
  Znovu posoudit i případné osvobození při rozdílném seskupení. Historický souhlas MF se společným
  započtením sám nerozhoduje o dnešním rozsahu druhu.
- **Uzavření vypsané opce v jiném roce.** Spojit přijetí prémie 80 000 Kč v prosinci 2025 a úhradu
  30 000 Kč za uzavření v lednu 2026 společným ID kontraktu. Srovnat náklad v roce úhrady s přiřazením
  k roku prémie. Určit, zda by druhý postup vyžadoval změnit dřívější přiznání. Nepřenášet ztrátu automaticky.
- **Přiřazení opce a akcie.** U vypsané prodejní opce spojit prémii 10 000 Kč s nákupem akcií za 200 000 Kč
  a pozdějším prodejem. Porovnat samostatnou prémii s pořizovací cenou 190 000 Kč. Ověřit i časově osvobozený
  prodej. Prémii nezapočítat dvakrát. Zvlášť vymezit opce vedoucí k prodeji akcií.

Příklady rozlišují možné dopady. Neurčují, který postup je přípustný. Nejdřív doložit výklad a minimální
vstupy, teprve poté rozhodnout v ADR podle [verzování scénářů](../adrs/0017-2026-12-15-verze-scenaru.md),
zda má jít o samostatné varianty nebo výslovnou volbu v modelu. Požadovat stálé ID výkladu v dokladu,
původ částek a porovnání přes `diff` včetně dotčených let. Volba bez potřebných údajů musí být odmítnuta.
Pro účetní operace brokera neodvozovat žádný výklad z názvu sloupce nebo znaménka částky.
