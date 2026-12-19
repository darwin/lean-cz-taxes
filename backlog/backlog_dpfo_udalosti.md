# [backlog_dpfo_udalosti] Dividendy a srážky z výpisu brokera

Český rezident dnes ručně sčítá hrubé dividendy a srážky za státy a musí udržet shodu příjmů
s [podklady pro zápočet](../doc/vstup/prijmy.md#zahraniční-příjmy-a-zápočet). Umožnit přepočet téhož
soukromého výpisu pro obecný a samostatný základ. Nejdřív jeden poplatník a roční DPFO 2025–2027.
Nejvíc práce vyžaduje dohledatelnost částek od souboru po výsledek.

## Návrh vstupu a výpočtu

- Jeden řádek za výplatu s vlastním ID, dnem, druhem, státem zdroje, měnou, hrubou částkou a srážkou
  ve stejné měně, kurzem a přepočtenými částkami. Vyžadovat výslovnou nulu u výplaty bez srážky.
  Zahrnout jen doložené zahraniční dividendy bez výdajů s potvrzeným prostým zápočtem. Stát ani sazbu
  smlouvy neurčovat ze sídla brokera. Odmítnout čistou platbu bez rozpisu a nepodporované druhy.
- Zapsat shodné údaje do Markdownu nebo místního CSV se stálými ID podle
  [ADR 0019](../adrs/0019-2026-12-19-pojmenovane-doklady.md). Použít stávající pravidla pro cesty,
  původ hodnot, dědění, chybějící údaje a snímky. Nepřidávat čtečky formátů jednotlivých brokerů.
- Přepočet ověřit v Leanu. Sdílet kontrolu kurzu s [přeshraničními platbami](../CzTax/Linked/International.lean)
  při zachování jejich chování. Uvést, na kolik jednotek měny se kurz vztahuje. Vyžadovat jednu potvrzenou
  metodu podle [§ 38 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38) za období. Ověřit den i rok,
  kladný kurz, u Kč kurz 1 a vztah srážky k hrubému příjmu.
- Zachovat původní přesnost a podklady k haléřům. Částky nesčítat z jednotlivě zaokrouhlených celých korun.
  U necelého ročního úhrnu vyžádat potvrzení sousední celé Kč s původem podle
  [otázky 16](../doc/otazky.md#16-celé-koruny-u-zahraničního-zápočtu). Oddělit kontrolu aritmetiky
  od potvrzení směru zaokrouhlení. Chybějící rozhodnutí musí být vidět v `pending` a blokovat úplný výsledek.
- Základ zvolit společně pro všechny způsobilé příjmy podle
  [§ 8 odst. 8](../sources/esbirka/sb-1992-586/2026-08-01.md#-8).
  Odvodit `kapital.ostatni` nebo `samostatnyZaklad.zahranicniDividendy` a `zapocetZahranicniDane` po státech.
  Nepřipustit souběh s ručními součty ani po dědění variant. Různé smluvní sazby v jednom státě hlásit
  jako nepodporovaný souběh. Nepoužít průměrnou sazbu.

## Ověření

Syntetický rok 2026, mzda 600 000 Kč, jen základní sleva. Ve státě A dvě výplaty po 2 000 EUR se srážkou
300 EUR na každou při kurzu 25 Kč/EUR a limitu 15 %. Ve státě B jedna výplata 2 000 USD se srážkou
200 USD při kurzu 20 Kč/USD a limitu 10 %. Kurzy i smlouvy jsou smyšlené.

- Ruční vstup má hrubý příjem 140 000 Kč a dvojice příjem a daň 100 000 a 15 000 Kč za A,
  40 000 a 4 000 Kč za B. Čistý model dává roční daň 61 160 Kč v obou základech.
  S korekcemi vychází 61 164 Kč v obecném a 61 160 Kč v samostatném základu.
  Tyto částky byly ověřeny na ručním vstupu. Chování koeficientu ověřit i proti
  [přílohám 3 a 4](../validation/formulare/dpfdp7-prilohy.json) pro oba doložené roky.
- Porovnat všechny tři způsoby zadání, rozpis zápočtů za státy a [návod EPO](../doc/epo.md#co-přenášíme)
  v letech 2025 a 2026. Ruční části XML jasně označit. Nepřidávat export nových příloh.
- Ověřit dvě platby s haléři, chybný kurz, záměnu měny, duplicitní ID a opravu srážky v odvozené variantě.
  Chyba ukáže cestu a řádek CSV. `show` a doklad dohledají všechny zdrojové řádky součtu.
  Staré scénáře i snímky beze změny. Navážou [prodeje akcií](backlog_dpfo_udalosti_akcie.md).
