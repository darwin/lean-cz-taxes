# Rozhodnutí 0066 – Soudní rozhodnutí jako vnější případy

Datum: 2026-12-25 · Stav: přijato

## Kontext

Formuláře a úřední příklady ukazují, jak zákon vykládá úřad. Chyba, ve které se s úřadem shodneme, jimi projde. Soud
rozhoduje právě spory o výklad a často uvede i částky. Myšlenku jsme převzali z
[příbuzných projektů](../sledovani/techniky.md) (T30).

První rozhodnutí odhalila dvě chyby ve výpočtu za rok 2020. Model neodečítal
[ztrátu z minulých let](../otazky.md#34-ztráta-z-minulých-let-a-solidární-zvýšení-v-roce-2020--16a) u solidárního
zvýšení daně, stejně jako pokyny k přiznání. Zdravotní pojistné OSVČ naopak zvyšoval o neuhrazené pohledávky.

## Rozhodnutí

1. Soudní rozhodnutí je další druh vnějšího případu ve složce [`validation/rozsudky/`](../../validation/rozsudky/).
   Platí pro něj stejná kontrola a [formát](../overeni.md#formát-záznamu) jako pro ostatní.
2. Záznam rozlišuje oporu výsledku. Nesporná částka převzatá ze spisu říká méně než výsledek, který soud dovodil.
3. Uvádíme i další postup ve věci. Zrušené rozhodnutí použijeme, jen když se důvod zrušení výsledku netýká.
4. Bereme jen veřejná anonymizovaná rozhodnutí a z nich jen čísla, bez kterých výpočet nejde zopakovat.
   Jména, iniciály ani názvy firem nezapisujeme.
5. Co text neuvádí, zvolíme tak, aby to výsledek neměnilo, a volbu popíšeme.
6. Kde se soud a model liší, rozhoduje důvod. Publikovaný výklad Nejvyššího správního soudu převezmeme a rozpor s
   úřední pomůckou zapíšeme mezi [otevřené otázky](../otazky.md). Zřejmou chybu v textu zapíšeme jako odchylku.

## Zamítnuté alternativy

- **Citovat rozhodnutí v modelu jako předpis.** Citace se strojově porovnává s textem e-Sbírky. Rozhodnutí v ní nejsou
  a pravidlo samo nevytvářejí, jen ho vykládají.
- **Stahovat rozhodnutí při kontrole.** Vyhledávač soudu hromadné dotazy odmítá. Hodnoty proto držíme v záznamech a
  text ověříme jednou při zápisu.
- **Doměrky jako rozdíl dvou výpočtů.** Formát by potřeboval druhý vstup. Stačí zvolit ostatní příjmy tak, aby původní
  daň vyšla nulová.

## Dopady

Nové rozhodnutí vyžaduje ruční výběr a kontrolu odstavců. Vhodných je málo, většina částky neuvádí nebo se týká let před
rokem 2020. Starší případ porovnáme jen tehdy, když se pravidlo nezměnilo, a důvod uvedeme.
