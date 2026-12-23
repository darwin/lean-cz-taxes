# Rozhodnutí 0041 – Slevy na sociálním pojistném

Datum: 2026-12-23 · Stav: přijato

## Kontext

Pojistné ze mzdy model počítal jen běžnými sazbami. Zaměstnavatel přitom může od února 2023 uplatnit slevu za vybrané
zaměstnance na kratší úvazek, od roku 2025 má slevu pracující důchodce a od roku 2026 zaměstnanec na sezónní dohodě v
ovocnářství a zelinářství. O slevě rozhodují data, hodiny a výdělky, které se mezi měsíci mění.

## Rozhodnutí

1. Nárok je položka v `prace.slevyPojistneho` s obdobím `od` a `do`. Období potvrzuje skutečnosti, které model nepozná,
   například věk nebo výplatu důchodu. Úvazek, hodiny, výdělky, lhůty a souběh posuzuje model.
2. Data jsou celá včetně roku. Nárok tak platí i v dalším roce řady a včasnost oznámení lze porovnat přes přelom roku.
3. Každý měsíc má vlastní posouzení se všemi překážkami najednou. Nesplněná podmínka není chyba, měsíc se počítá bez
   slevy.
4. Chybějící hodiny u pracovního poměru jsou chyba. Splnění limitů neodhadujeme.
5. `socialniZamestnance` a `socialniZamestnavatele` ve výplatách znamenají pojistné po slevě. Částku před slevou a slevu
   nesou samostatná pole, která se objeví jen u scénáře se slevou.
6. Slevu zaměstnavatele v propojené firmě počítáme jednou z úhrnu základů všech zaměstnanců (§ 7b odst. 1).
7. Věta `employer_claims_keep_employee` dokládá, že nárok zaměstnavatele nemění slevu zaměstnance, a tedy ani jeho
   čistou mzdu.

## Zamítnuté alternativy

- Přepínač měsíců se slevou by nechal ověření podmínek na uživateli. Právě hranice úvazku, 138 hodin a lhůta oznámení
  ale o slevě rozhodují.
- Výpočet věku z data narození by do scénáře přidal osobní údaj, a většinu ostatních důvodů by stejně nepokryl.
- Slevy u `mzdyPoMesicich` by potřebovaly vztahy, dny i hodiny, tedy totéž co `prace`.

## Dopady

Do tabulky přibyly řádky `slevy na pojistnem`. Scénáře bez nároku počítají totéž co dřív. [Návod](../vstup/prijmy.md#slevy-na-sociálním-pojistném) popisuje vstup,
[hranice modelu](../hranice-modelu.md#pojistné-zaměstnance) předpoklady.
