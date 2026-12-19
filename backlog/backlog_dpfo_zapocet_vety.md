# [backlog_dpfo_zapocet_vety] Kdy samostatný základ změní daň z dividendy

Investor se rozhoduje, kam zahrnout všechny způsobilé zahraniční dividendy.
[Meze zápočtu a dva opačné výsledky za rok 2026](../doc/vysledky.md#zápočet-zahraniční-daně-a-volba-základu)
už dokazuje [Lean](../CzLaw/Zdp/Dpfo/ForeignCredit.lean). Zbývá obecná věta, která vysvětlí rozdíl
pomocí sazeb, nevyužité slevy a skutečně uplatněného zápočtu. Vstup ani výpočet se nemění.

## Rozsah důkazu

- Pro vyhlášené parametry `[p.Enacted]` porovnat dvě volání `computeCredited` u českého rezidenta se mzdou
  a jednou hrubou dividendou. Ta je jediným příjmem podle
  [§ 8 odst. 8](../sources/esbirka/sb-1992-586/2026-08-01.md#-8). Stejnou položku zápočtu přesunout spolu
  s dividendou. Připustit i nulovou srážku.
- Jen základní sleva, bez dětí, dalších příjmů a odpočtů. Vymezit předpoklad, že v obou variantách
  [§ 38b](../sources/esbirka/sb-1992-586/2026-08-01.md#-38b) ponechá vypočtenou daň beze změny.
  Porovnávat `annualNet`. Výši doplatku ani peněžní tok věta neřeší.
- V [čistém modelu](../CzLaw/Zdp/Dpfo/Model.lean) označit přírůstek daně podle § 16 před zápočtem a slevou
  při přidání dividendy jako Δ, daň podle [§ 16a](../sources/esbirka/sb-1992-586/2026-08-01.md#-16a) jako S.
  G a Z jsou skutečná snížení daně v celých Kč zápočtem v obecném a samostatném základu, tedy daň před zápočtem
  minus daň po zápočtu zaokrouhlená nahoru. U a V jsou nevyužité části základní slevy u samotné mzdy
  a u mzdy s dividendou po zápočtu.

## Co má Lean dokázat

1. Rozdíl roční daně při volbě samostatného základu proti obecnému je `S − Δ + G − Z + U − V`.
   Rozlišit úsporu, shodu a zvýšení. Zaokrouhlení obou základů i daní ponechat ve výrazech.
2. Pro dividendu `100 × n` Kč, stejný účinný zápočet a mzdu, jejíž zaokrouhlený základ už dosáhl
   [hranice vyšší sazby](../CzLaw/Zdp/Dpfo/Params.lean), při vyčerpané slevě v obou variantách dokázat
   úsporu `8 × n` Kč. Využít věty o [§ 16](../CzLaw/Zdp/Dpfo/Theorems.lean).
3. Zůstane-li i součet v nižším pásmu a platí-li stejné podmínky na dividendu a zápočet,
   určit zvýšení podle části slevy, kterou by dividenda v obecném základu využila. Zahrnout i rovnost.

## Jak ověřit

Pro roky 2025–2027 prověřit poslední celý stokorunový základ pod hranicí, přechod přes ni, první nad ní
a dividendy s posledními dvěma číslicemi 00, 01 a 99. Ověřit i případ zásahu § 38b mimo předpoklady.
Zachovat výsledky −16 000 a +30 000 Kč a doplnit ukázku shody. Na
[přílohách 3 a 4](../validation/formulare/dpfdp7-prilohy.json) za roky 2025 a 2026 odlišit zaokrouhlený
koeficient v `CzFixes`. Pro rok 2027 neodvozovat chování formuláře.
U výsledků výslovně uvést, co platí při odlišném zápočtu nebo při bonusu na děti.
