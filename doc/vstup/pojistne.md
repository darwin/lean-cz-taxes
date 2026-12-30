# Pojistné OSVČ a OBZP

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

Roční pojistné OSVČ vybíráte zadáním příslušných měsíců v objektu `pojistne`. Pro obě pojistná rozhodují
jiné okolnosti. Při běžném výpočtu bez rozpisu záloh znamená vynechání příslušných polí, že se tato složka
nespočítá. [Příklad vedlejší činnosti](../halere.md)

[Zdravotní pojistné OSVČ](#zdravotní-pojistné-osvč) · [Důchodové pojistné OSVČ](#důchodové-pojistné-osvč) · [Zdravotní pojistné OBZP](#zdravotní-pojistné-obzp)

## Březen až srpen 2020

Pro důchodové pojistné počítejte měsíce po vyloučení celých měsíců s dávkou jako na řádku 22 přehledu ČSSZ.
Zbývá-li u jednoho druhu činnosti všech dvanáct měsíců, model započítá šest měsíců úlevy. Při jednom až
jedenácti měsících uveďte v `pojistne`, kolik z nich připadá na březen až srpen včetně (řádek 23).

| Pole | Kdy ho zadat |
| --- | --- |
| `ulevaHlavniMesicu` | U hlavní činnosti za každý započtený měsíc odečteme až 2 544 Kč z důchodového pojistného. |
| `ulevaVedlejsiMesicu` | U vedlejší činnosti za každý započtený měsíc odečteme až 1 018 Kč. |
| `ulevaZdravotniMesicu` | Zdravotní minimum jen v části roku bez rozpisu záloh. Za měsíc považujeme za zaplacených 2 352 Kč. |

Při změně druhu činnosti může součet prvních dvou polí dosáhnout nejvýše šesti. Například při změně
z hlavní činnosti na vedlejší 1. července bez vyloučení uveďte čtyři měsíce hlavní a dva vedlejší.
Pokud nemocenské trvalo celý březen a duben, uveďte dva měsíce hlavní a dva vedlejší jako
v [příkladu ČSSZ](../../validation/priklady/cssz-prehled-krok-za-krokem.json).
Úleva sníží důchodové pojistné nejvýš na nulu.

Při použití `zdravotniZalohy` určí měsíce i částku rozpis. Nad minimální zálohu se platba odkládá
do vypořádání. Do `zaplaceno` u obou pojištění patří pouze skutečně zaplacené zálohy započtené na tento rok.
V souhrnu `castky.zdravotni` je částka po zápočtu. Tabulka pro přehled uvádí pojistné a zápočet zvlášť.
[Pokyny ČSSZ](https://eportal.cssz.cz/documents/20122/35805/OSVC_2020_Pokyny_k_vyplneni.pdf#page=2) a
[vysvětlení VZP](https://www.vzp.cz/o-nas/nejcasteji-resite/otazka/jak-je-to-ted-se-zalohami-osvc)
popisují zvláštní postup v roce 2020.

## Zdravotní pojistné OSVČ

`zdravotniMinimumMesicu` je počet kalendářních měsíců roku, ve kterých pro OSVČ platil minimální vyměřovací
základ (řádek 6 přehledu pro zdravotní pojišťovnu). Měsíc se nezapočte, pokud po celý kalendářní měsíc
poplatník nebyl OSVČ, měl jako OSVČ nárok na nemocenské či peněžitou pomoc v mateřství (od roku 2026 také na dlouhodobé
ošetřovné), anebo pro něj platila výjimka z minima.

Výjimku má zaměstnanec, který ze zaměstnání odvádí pojistné aspoň z minimálního vyměřovacího základu
zaměstnance, osoba, za kterou platí pojistné stát, držitel průkazu ZTP nebo ZTP/P a osoba v důchodovém věku
bez nároku na důchod (§ 3a odst. 3 a 4 zákona č. 592/1992 Sb.).

Hodnota 12 tedy znamená činnost po celý rok bez výjimky, hodnota 0 výjimku po celý rok. Do roku 2025 lze do
`jinaVyjimka` zahrnout i osobní celodenní péči podle tehdejšího § 3 odst. 8 písm. c). U varianty, která byla aspoň část
roku v paušálním režimu a nesplnila § 7a, použije CLI vždy 12 měsíců (§ 3a odst. 7 věta druhá).

Tabulka pak přidá roční pojistné a při zadaném objektu `tok` také to, kolik po dani a pojistném zbude.

### Zdravotní zálohy

Pro měsíční rozpis u jedné pojišťovny slouží `pojistne.zdravotniZalohy`. Seznam `cinnost` obsahuje měsíce
výkonu (výchozí celý rok). Do `stat`, `zamestnaniSMinimem` a `jinaVyjimka` patří celé měsíce splňující
odpovídající výjimku podle § 3a. Z nich model odvodí také počet měsíců s ročním minimem. Při `zahajeni:true`
činí povinná měsíční záloha s minimem 3 143 Kč za rok 2025 a 3 306 Kč za rok 2026.

U pokračující činnosti platí `dosavadniZaloha` alespoň v nové minimální výši do měsíce, za který již platí nový
`prehled` s poli `mesic`, `vymerovaciZaklad` a `mesicuVykonu`. Do `mesic` patří měsíc podání nebo zákonné lhůty podle §
8 odst. 2, do `mesicuVykonu` i měsíc, ve kterém činnost trvala jen část. Případná individuálně povolená snížení záloh se
neposuzují.

Volitelné `zaplaceno` je skutečně započtená platba za rok.
[VZP k výjimkám od roku 2026](https://www.vzp.cz/o-nas/tiskove-centrum/otazky-tydne/ktere-osvc-nemusi-hradit-zalohy-v-roce-2026)

Do roku 2025 může mít státní pojištěnec u pokračující činnosti nulové roční minimum a současně platit zálohu
z předchozího přehledu. V prvním roce činnosti státní pojištěnec zálohy neplatí.

Do `zamestnaniHlavniZdroj` zadejte měsíce souběhu se zaměstnáním, kdy SVČ nebyla hlavním zdrojem příjmů (§ 8 odst. 3 ve
znění do roku 2025). Pole `zamestnaniSMinimem` určuje roční minimum samostatně. Do `neschopnost` patří celé měsíce
pracovní neschopnosti nebo karantény pro zproštění zálohy podle § 7 odst. 2.

Nárok na dávku rozhodný pro krácení ročního minima se zadává v `jinaVyjimka`. Od roku 2026 se zálohy neplatí ani v
dalších měsících bez minima podle § 3a.

### Přehled pro zdravotní pojišťovnu

Příkaz `prehled` vypíše řádky tiskopisu, které stačí opsat, a novou zálohu.

<!-- overit -->
```bash
./alenka prehled examples/scenare/prehled.md
```

[Ukázka](../../examples/scenare/prehled.md) porovnává celý rok s minimem a rok, ve kterém od července začal důchod.

| Řádek | Celý rok s minimem | Od července v důchodu |
| --- | ---: | ---: |
| 6 – měsíce s minimem | 12 | 6 |
| 14 – vyměřovací základ | 300 000 | 139 671 |
| 16 – pojistné | 40 500 | 18 856 |
| 41 – zaplacené zálohy | 37 716 | 37 716 |
| 43 – přeplatek, minus je doplatek | −2 784 | 18 860 |

Řádky 41 a 43 se objeví, když scénář obsahuje `zaplaceno`. Měsíce činnosti pro řádek 4 bere příkaz z `cinnost`, případně
z měsíců důchodového pojištění. Novou zálohu ukáže pro obě situace, vyberte tu podle stavu při podání. Nulu platí i ten,
kdo už nepodniká nebo má hlavní příjem ze zaměstnání.

Přehled lze sestavit za roky 2020 až 2026. Za rok 2026 tiskopis ještě nevyšel, řádky odpovídají poslednímu vydanému.
Když se tiskopis od zákona liší, výstup na to upozorní. Které případy příkaz nepokrývá, uvádějí
[hranice modelu](../hranice-modelu.md#zdravotní-pojistné-osvč).

## Důchodové pojistné OSVČ

Pro šest měsíců hlavní a šest měsíců vedlejší činnosti bez vyloučení stačí zadat
`"pojistne": {"duchodoveHlavniMesicu": 6, "duchodoveVedlejsiMesicu": 6}`. Každý měsíc výkonu patří k jednomu
druhu. Pokud důvod pro vedlejší činnost trval alespoň po část doby výkonu v daném měsíci, počítá se měsíc
jako vedlejší (§ 9 odst. 7 zákona č. 155/1995 Sb.). Vedlejší činnost uveďte už v řádném přehledu, později
ji opravným přehledem nezměníte (§ 15 odst. 5 zákona č. 589/1992 Sb.).

Měsíc se do minima nezapočte, pokud měla jako OSVČ po celou dobu výkonu činnosti v daném měsíci nárok na
výplatu nemocenského, peněžité pomoci v mateřství nebo dlouhodobého ošetřovného (§ 5b odst. 2 zákona č.
589/1992 Sb.). Vedlejší je činnost například při zaměstnání, při nároku na výplatu invalidního důchodu, po
přiznání starobního důchodu, při osobní péči o dítě do 4 let a u nezaopatřeného dítěte (§ 9 odst. 6 zákona
č. 155/1995 Sb.).

Tabulka pak přidá účast na pojištění, vyměřovací základ a roční pojistné, u vedlejší činnosti také rozhodnou
částku. Při výpočtu, kolik zbude, se odečtou jen pojistná, o která varianta žádá.

Další pole objektu `pojistne` popisuje
[Důchodové pojistné OSVČ](../hranice-modelu.md#důchodové-pojistné-osvč): `zahajeniOsvc` pro snížené minimum
po zahájení činnosti, `zakladyZeZamestnani` pro souběh se zaměstnáním a `starobniDuchodMesicu` pro slevu při
výplatě starobního důchodu.

### Volitelné zvýšení pojistného

Dobrovolné volby zadejte jako `pojistne.duchodovaPrihlaska` (přihláška k účasti při vedlejší činnosti pod
rozhodnou částkou) a `pojistne.duchodovyUrcenyZaklad` (roční vyměřovací základ určený nad povinnou výši).
Tabulka přidá řádek `duchodove: navic proti povinnemu`.

Celoroční vedlejší činnost se základem 110 000 Kč zaplatí s přihláškou 18 877 Kč místo nuly. Hlavní činnost
se základem 600 000 Kč a určeným základem 400 000 Kč zaplatí 116 800 Kč místo 96 360 Kč. Určený základ pod
povinným základem, nad ročním maximem nebo bez účasti skončí chybou.

Volby vyžadují jediný druh činnosti a běžný režim.

### Důchodové zálohy

Měsíční rozpis záloh přidá `pojistne.duchodoveZalohy`. Objekt `prehled` uvádí `mesic` podání přehledu v běžném roce,
`danovyZaklad` předchozího roku a `mesicuVykonu`. Do roku 2023 se použije 50 %, při snížení už v měsíci podání. Od roku
2024 platí od následujícího měsíce záloha z 55 % průměrného měsíčního základu, do té doby `dosavadniZaloha`, vždy aspoň
ve výši minimální zálohy daného měsíce. Podáte-li přehled pozdě, zadejte měsíc, ve kterém měl být podán
(§ 14 odst. 6 zákona č. 589/1992 Sb.). Do roku 2023 pak rozpis ukáže nižší zálohu už za měsíc lhůty, zákon ji ale
dovolil až za měsíc, ve kterém jste přehled opravdu podali.

Při základu 600 000 Kč za dvanáct měsíců vychází 8 030 Kč. Seznam `mesice` omezí rozpis na měsíce, za které
se záloha platí (výchozí celý rok). Volitelné `zaplaceno` doplní řádek doplatku nebo přeplatku proti ročnímu
pojistnému. Rozpis vyžaduje jediný druh činnosti a běžný režim.
[Předpoklady rozpisu](../hranice-modelu.md#důchodové-pojistné-osvč)

## Zdravotní pojistné OBZP

Objekt `obzp` obsahuje příznak `trvalyPobyt` v ČR a tři seznamy měsíců `zamestnani`, `osvc` a `stat`. Uveďte
i prázdné seznamy. Do seznamu patří měsíc s alespoň jedním dnem zaměstnání zakládajícího účast, samostatné
činnosti nebo platby státem.

Model připojí také měsíce s pojištěným zaměstnáním z měsíčních mezd, dohod či rozpisu `prace`.
Z `prace.zdravotni` zohlední `osvcMinimum` a dny s důvodem `stat`. Při použití `prace` započte
také celé měsíce v `pojistne.zdravotniZalohy.stat`. Samotné zadání práce
výpočet OBZP nezapne, k tomu slouží objekt `obzp`.
