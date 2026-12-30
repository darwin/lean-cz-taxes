# Roční pojistné v paušálním režimu

[Výkladové otázky](../otazky.md) · Otázka 10 · Částečně vyřešeno · `otazka_pausal_saldo`

Paušální záloha obsahuje zálohy na obě pojistná. Každá se zaokrouhluje nahoru, i když zákon o pojistném na zdravotní
pojištění zaokrouhlení zálohy výslovně neupravuje (§ 2 odst. 2 a § 8a zákona č. 592/1992 Sb.). Je-li daň rovna paušální
dani, určí se pojistné z ročního vyměřovacího základu pásma (§ 5b odst. 3 a § 7 odst. 1 písm. e) bod 1 a odst. 3 zákona
č. 589/1992 Sb., § 3a odst. 5 až 7 a § 2 zákona č. 592/1992 Sb.). Jako vyměřené pojistné ho evidují § 38la odst. 3 a §
38lj zákona o daních z příjmů. Se „částí záloh převyšující pojistné“ poplatníků, jejichž daň je rovna paušální dani,
počítá § 20 odst. 2 písm. d) zákona č. 592/1992 Sb. Finanční správa zveřejnila výši měsíčních záloh i postup pro
poplatníka, který splní podmínky režimu. [FS – obecné informace, placení paušálních záloh](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace),
[ČSSZ – OSVČ v paušálním režimu](https://www.cssz.gov.cz/osvc-v-pausalnim-rezimu)

**Pro poplatníka je výsledek při stejném pásmu a řádné úhradě všech předepsaných záloh 0 Kč.** Finanční správa při
splnění těchto podmínek uvádí, že na konci roku nevzniká doplatek ani přeplatek. Takto dopad plateb popisuje i důvodová
zpráva k zavedení tří pásem. [Finanční správa – placení záloh](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace), [Ministerstvo financí, důvodová zpráva, str. 8](https://mf.gov.cz/assets/attachments/2022-05-09_Duvodova-zprava-MPR-danove-zakony.pdf#page=8)

| Pásmo v roce 2026 | Roční daň a pojistná podle modelu | Dvanáct záloh | Rozdíl ročního modelu proti zálohám | Saldo při řádné úhradě stejného pásma podle FS |
| --- | ---: | ---: | ---: | ---: |
| I | 109 928 Kč | 109 944 Kč | −16 Kč | 0 Kč |
| II | 200 936 Kč | 200 940 Kč | −4 Kč | 0 Kč |
| III | 325 666 Kč | 325 668 Kč | −2 Kč | 0 Kč |

V prvním pásmu se při výpočtu z ročního základu zaokrouhlí důchodové pojistné na 69 064 Kč a zdravotní na 39 664 Kč.
Zálohy ve výši 5 756 Kč a 3 306 Kč dají za dvanáct měsíců 69 072 Kč a 39 672 Kč. Při stejné délce účasti v témže pásmu
je rozdíl obou postupů menší než 2 Kč za měsíc (věta `settlement_bounds`). Tabulka CLI také porovná zůstatek peněz po
ročních modelových částkách se zůstatkem po zaplacení předepsaných záloh.

Otevřené zůstává přesné rozúčtování zaokrouhlení mezi obě pojistná v evidenci správce daně. Podklady pro poplatníka
neuvádějí samostatné roční předpisy. Při oznámení jiné výše daně se vypořádá rozdíl mezi pásmy. Při vyšší úhradě po
zpětné červencové změně prvního pásma FS samostatně potvrdila přeplatek 4 932 Kč za šest měsíců. Při nesplnění § 7a se
skutečné zálohy zúčtují v přiznání a obou přehledech. [FS – oznámení jiné výše daně](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok), [FS – změna záloh od 1. 7. 2026](https://app.fs.gov.cz/dotazy-verejnosti/dotaz/zmena-pausalnich-zaloh-pro-prvni-pasmo-od-1-7-2026-4578)
