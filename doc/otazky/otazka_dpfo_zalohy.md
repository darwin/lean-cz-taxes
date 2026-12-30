# Poslední známá daňová povinnost pro zálohy (§ 38a)

[Výkladové otázky](../otazky.md) · Otázka 12 · Otevřeno · `otazka_dpfo_zalohy`

Otevřeno. Podle § 38a odst. 1 se výše a periodicita záloh určí z poslední známé daňové povinnosti. Poplatník z ní
vyloučí příjmy a výdaje podle § 10 a nezahrnuje do ní daň ze samostatného základu podle § 16a. Zákon neříká, zda jde o
daň před slevou na děti, nebo po ní. Pokyn Finanční správy, který by ji přiřadil k řádku přiznání, jsme nedohledali.

- **Čtení A (model):** daň po slevách podle § 35ba a po slevě na děti, tedy částka odpovídající dani poplatníka bez
  samostatného základu. Daňový bonus ji nesnižuje pod nulu.
- **Čtení B:** daň po slevách podle § 35ba před slevou na děti.
- **Dopad:** jen u poplatníků se zvýhodněním na děti. Při dani 59 160 Kč a dvou dětech (37 524 Kč) vychází podle čtení A
  21 636 Kč a zálohy nevzniknou. Podle čtení B by vznikly dvě zálohy po 23 700 Kč.
- **Elektronický formulář** (ověřeno 12. 12. 2026 na období 2025): stránka Zálohy přiznání odpovídá čtení A. Při dani 59
  160 Kč po slevách podle § 35ba a dvou dětech, tedy 21 636 Kč po slevě na děti, uvádí, že poslední známá daňová
  povinnost nepřesáhla 30 000 Kč a zálohy se neplatí. Příjmy § 10 vylučuje a při mzdě od 15 % do 50 % základu dává
  poloviční zálohy shodně s modelem. Při zápočtu zahraniční daně vychází stejně jako model z daně po zápočtu.
- **Podíl příjmů ze zaměstnání.** Test 15 % a 50 % podle [§ 38a odst. 5](../../sources/esbirka/sb-1992-586/2026-08-01.md#-38a) počítá jen s dílčím základem, ze kterého měl
  plátce povinnost srazit zálohy podle § 38h. Pokyny k řádku 35 přiznání za roky 2025 a 2026 tam řadí část příjmů z
  řádku 31, u které plátce tuto povinnost neměl, a uvádějí, že tento úhrn slouží ke stanovení záloh podle § 38a. Příjmy
  podle § 6 odst. 4 zahrnuté do přiznání podle § 36 odst. 6 zdanil plátce do roku 2026 srážkou, model je proto z
  čitatele vylučuje a ve jmenovateli ponechá. Od roku 2027 jsou podle [§ 6 odst. 4](../../sources/esbirka/sb-1992-586/2027-01-01.md#-6) samostatným základem pro zálohu
  podle § 38h, kterou § 38h odst. 10 započte na daň, a v čitateli zůstávají. Při deseti DPP po 10 000 Kč zahrnutých do
  přiznání, kapitálovém příjmu 500 000 Kč a dani 59 160 Kč vycházejí za roky 2025 a 2026 dvě plné zálohy po 23 700 Kč,
  za rok 2027 dvě poloviční po 11 900 Kč. Stránku Zálohy elektronického formuláře jsme pro tuto kombinaci neověřili,
  řádek 35 v něm vyplňuje poplatník. [Pokyny za rok 2025, str. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_33.pdf#page=2), [pokyny za rok 2026, str. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2)
- **Přirážka od roku 2027 po nesplnění § 7a.** Model započítává přirážku podle [§ 16ab odst. 4 až 6](../../sources/esbirka/sb-1992-586/2027-01-01.md#-16ab) i při výpočtu
  záloh. [§ 38a odst. 1](../../sources/esbirka/sb-1992-586/2027-01-01.md#-38a) vychází z daně vypočtené v přiznání a přirážku z ní nevylučuje. Po vyloučení § 10 a
  samostatného základu se nejprve znovu určí bonus. Z přirážky se do daně dostane jen část, kterou bonus nepokryl. Při
  dani 24 660 Kč a celoroční přirážce 16 800 Kč je tak poslední známá daň 41 460 Kč a vycházejí dvě zálohy po 16 600 Kč.
  Při zvýhodnění na dvě děti vychází 3 936 Kč a zálohy nevzniknou. Bez zahrnutí přirážky by v prvním příkladu nevznikly
  zálohy vůbec. Výklad čeká na ověření proti formuláři za rok 2027.
- **Zápočet zahraniční daně.** [§ 38f odst. 2](../../sources/esbirka/sb-1992-586/2025-02-15.md#-38f) snižuje přímo daňovou povinnost. [§ 38a odst. 1](../../sources/esbirka/sb-1992-586/2025-02-15.md#-38a) bere částku vypočtenou v
  přiznání a neukládá zápočet přičíst zpět. Model proto znovu vypočte daň i strop zápočtu po vyloučení § 10 včetně
  zahraničních příjmů a daně tohoto druhu. Samostatný základ podle § 16a i jeho zápočet vynechá. V [obou bězích EPO](../../validation/formulare/dpfdp7-prilohy.json)
  vycházejí i v čistém modelu nulové zálohy a dvě zálohy po 11 900 Kč. V prvním případě dává přesný koeficient povinnost
  19 160 Kč, zaokrouhlený 19 155 Kč. Při souběhu s § 10 zobrazuje stránka Zálohy jen pásmo poslední známé daně,
  periodicitu a výši platby.

**Jakou přesnost potřebuje přepočet po vyloučení § 10.** Ve dvou [bězích EPO za rok 2026](../../validation/formulare/dpfdp7-prilohy.json)
byla mzda 190 000 Kč, základ ze živnosti 400 000 Kč, kapitál 410 000 Kč a příležitostný příjem 100 000 Kč.
Po vyloučení příležitostného příjmu zbývá základ 1 000 000 Kč, sazba daně 15 % a poloviční zálohy.
Zahraniční daň byla 80 000 Kč. V obou případech EPO uvedlo dvě platby po 11 900 Kč.

| Zahraniční příjem v § 8 | Přesný podíl po vyloučení § 10 | Poslední známá daň v modelu | Jedna záloha v modelu | Záloha při zaokrouhlení nového podílu na dvě desetinná místa v % |
| ---: | ---: | ---: | ---: | ---: |
| 401 066 Kč | 40,1066 % | 59 001 Kč | 11 900 Kč | 11 800 Kč |
| 397 734 Kč | 39,7734 % | 59 500 Kč | 11 900 Kč | 12 000 Kč |

Výsledek tedy odpovídá přesnému přepočtu. Vnitřní přesnost EPO z konečné zálohy určit nelze.
Další dvojice běhů se lišila přiřazením příjmu 100 000 Kč podle § 10 do tuzemska nebo zahraničí.
U zahraniční varianty jsme v XML rozlišili příjem i jeho daň 20 000 Kč. Obě daly zálohu 11 900 Kč,
přestože na řádku 326 ročního přiznání vyšlo 59 994 Kč a 74 992,50 Kč.
