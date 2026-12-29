# Pásma, paušální daň a zálohy

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

Příklad `"pausalniRezim":{"pasmo":1}` předpokládá první pásmo na celý rok. Vstup do režimu a splnění dalších
podmínek ověřte podle [hranic modelu](../hranice-modelu.md#paušální-režim).
[Rozdíl mezi režimem a výdajovým paušálem](../faq.md#slovníček)

[Paušální režim](#paušální-režim) · [Měsíční paušální záloha](#měsíční-paušální-záloha) · [Paušální režim na další rok](#paušální-režim-na-další-rok)

## Paušální režim

Za rok 2020 režim nelze zadat. V letech 2021 a 2022 použijte `pasmo = 1` a vynechte `oznamenePasmo`.
V těchto dvou letech se vyhodnocuje jediná paušální daň s [nižšími hranicemi příjmů](../hranice-modelu.md#paušální-režim).
Tři pásma platí od roku 2023.

`pausalniRezim` přidá rozhodné příjmy, přípustná pásma, měsíční paušální zálohu zvoleného pásma a úhrn záloh
za měsíce v režimu. Je-li daň rovna paušální dani, přidá také pásmo, které určuje její výši, paušální daň,
obě pojistná, jejich součet a rozdíl proti předepsaným zálohám zvoleného pásma.

Záporné číslo říká, o kolik tyto zálohy převyšují roční částku modelu. Řádek
`saldo pri radne uhrade stejneho pasma` vyjadřuje výsledek podle pokynu Finanční správy za předpokladu plné
úhrady předepsaných záloh. Pro tento případ CLI se zadaným `tok` vypíše také částku, která poplatníkovi po
těchto platbách zbude.

Řádky běžné DPFO pak mají pomlčku a při výpočtu, kolik zbude, se odečtou paušální daň a pojistná. Není-li daň rovna
paušální dani, varianta se zdaní běžně. U výsledku stojí `Zdaněno běžně` s důvodem, nesplněná písmena § 7a odst. 1 uvede
rozpis `spocitej --detail`. Stejná varianta vypočte i roční zdravotní a důchodové pojistné.

Pro důchodové pojištění se bez dalších údajů předpokládá hlavní činnost po dobu uvedenou v `mesicu`. Pokud
se počet měsíců pro minimum liší nebo OSVČ v přehledu dokládá vedlejší činnost, zadejte odpovídající pole v
`pojistne`. [Hranice paušálního režimu](../hranice-modelu.md#paušální-režim)

### Vypořádání zaplacených záloh

Při nesplnění § 7a můžete do `pausalniRezim` doplnit například
`"zaplaceneZalohy": {"dan": 1200, "duchodove": 69072, "zdravotni": 39672}`. Pole `dan` je skutečně zaplacená
daňová část paušálních záloh pro řádek 86 přiznání. Obě pojistné částky převezměte z evidence příslušného
příjemce.

Na řádku 84 model odečte od `srazeneZalohy` už vrácený přeplatek `vracenyPreplatek`.
Pole `ostatniDanoveZalohy` a `vyplaceneBonusy` odpovídají řádkům 85 a 89.
Kladné `srazeneZalohy` současně aktivují výjimku podle § 38b. Do `ostatniDuchodoveZalohy` a
`ostatniZdravotniZalohy` patří ostatní zálohy započitatelné za stejný rok po případných vratkách.

Vynechané volitelné částky mají hodnotu 0 Kč. Kladný výsledek je doplatek, záporný je přeplatek nebo
částka k výplatě po započtení bonusu. Při výpočtu, kolik zbude, se celá roční povinnost odečte jednou.
[Pokyny k přiznání za rok 2026, 7. oddíl](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf)

### Přirážka od roku 2027

Od roku 2027 přidá `"prirazka": true` přirážku zprošťující evidence tržeb (§ 2b): 1 400 Kč za každý měsíc v
režimu k záloze, k paušální dani i k dani při nesplnění § 7a (§ 16ab odst. 4 až 6). Pole vyžaduje zvolené
první pásmo, splnění podmínek přihlášení přebírá ze vstupu. Tabulka roku 2027 nese řádek
`pausalni: prirazka za rok § 2b a § 16ab/4`. První pásmo s přirážkou za celý rok 2027 stojí 132 718 Kč místo
115 918 Kč.

## Měsíční paušální záloha

Měsíční zálohu spočítá `model/.lake/build/bin/alenka-model pausalni-zaloha 2027 1`. Příkaz vypíše daň, obě pojistná i
součet. Platné přihlášení k EET OFF zadáte například volbou `--eet-off 1000000`, jejímž argumentem jsou rozhodné příjmy
z předchozího roku. V prvním pásmu se záloha zvýší z 9 661 na 11 061 Kč.

Druhé a třetí pásmo činí 16 745 a 27 139 Kč. Za rok 2026 lze stejným příkazem spočítat zálohu po novele.
Roční varianta za rok 2027 s `pausalniRezim` vypíše stejné měsíční zálohy. Roční přiznání v JSON má
volitelný kořenový klíč `rok` s výchozí hodnotou 2026.
[Finanční správa k zálohám na rok 2027](https://financnisprava.gov.cz/cs/financni-sprava/media-a-verejnost/tiskove-zpravy-gfr/tiskove-zpravy-2026/pausalni-dan-2027-nove-zalohy-a-moznost-eet-off)

## Paušální režim na další rok

`python3 tools/flat_regime.py rezim.json` porovná pro odhad roku výdaje paušálem, skutečné výdaje a každé
přípustné pásmo paušálního režimu. Vyzkoušejte následující zadání.

<!-- overit: flat_regime -->
```json
{
  "rok": 2026,
  "predchoziRok": {"osvc": {"zivnost": 950000}},
  "odhad": {"osvc": {"zivnost": 1000000},
            "osobni": {"deti": [false, false]},
            "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}},
  "skutecneVydaje": 553656
}
```

Objekt `predchoziRok.osvc` nese příjmy končícího roku ve stejném členění jako roční výpočet, `odhad` je
varianta odhadovaného roku bez `pausalniRezim` a volitelné `skutecneVydaje` odhad skutečných výdajů.

Do `predchoziRok` patří povinné `osvc` a volitelně `nazev` a `kapital`. Úroky z podnikatelského účtu zadejte
do `kapital.urokyPodnikatelskehoUctu`. Přičítají se k příjmům pro výběr pásma, běžné výnosy z
`kapital.ostatni` nikoli. V `odhad.pojistne` zadejte `zdravotniMinimumMesicu` a měsíce hlavní či vedlejší
činnosti pro důchodové pojistné.

Bez vyčíslení obou pojistných nástroj režim nedoporučí. Vypočtenou nulu do porovnání zahrne.

Z příjmů předchozího roku nástroj určí pásma, která lze zvolit (§ 2a odst. 1 písm. b) a odst. 4). Živnost s
příjmy 1 500 001 Kč první pásmo v nabídce nemá. Každou volbu spočítá roční model a seřadí je podle odvodů.
Pásmo, u kterého by odhad nesplnil § 7a, se zdaní běžně, výstup to uvede s důvodem a volbou není.

V ukázce vychází se skutečnými výdaji 553 657 Kč stejných 109 928 Kč jako první pásmo, s výdaji o korunu
nižšími je pásmo o korunu levnější a nejnižší odvody 95 540 Kč mají výdaje paušálem.

Řádky `Odstup` říkají, o kolik Kč se smí každé pole odhadu pohnout dolů a nahoru, než se nejlepší volba
změní, a která volba ji vystřídá. Pod nimi najdete lhůtu oznámení o vstupu do paušálního režimu nebo o
změně pásma, tedy desátý den roku posunutý na pracovní den. Pro rok 2026 je to pondělí 12. ledna. Volba
`--json` vypíše stejné údaje strojově. [Předpoklady](../hranice-modelu.md#paušální-režim)

**Vstup do režimu zvýší i daň za předchozí rok**, pokud klientům zbývá zaplatit vaše faktury a za rok vstupu vám vyjde
paušální daň. Nástroj to připomene, ale nepočítá. Kolik to bude, zjistíte v ročním scénáři přes
[`osvc.prechod`](prijmy.md#změna-způsobu-uplatnění-výdajů), třeba podle
[hotového příkladu](../../examples/scenare/pausalni-rezim.md).
