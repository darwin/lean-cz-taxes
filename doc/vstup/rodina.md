# Odpočty, slevy a děti

[Reference JSON](../vstup.md) · [Scénáře](../scenare.md) · [Výsledky](../vystup.md) · [Dokumentace](../README.md)

[Šablona domácnosti](../../examples/sablony/domacnost.md) ·
[Rozdělení mezi manžele](../plany.md#rozdělení-v-domácnosti) ·
[Hranice modelu](../hranice-modelu.md#slevy-a-zvýhodnění-na-děti)

[Odpočty](#odpočty) · [Manžel a děti](#manžel-a-děti) · [Student a školkovné od roku 2027](#rok-2027)

## Rok 2027

Od roku 2027 lze znovu uplatnit slevu na studenta (§ 35bc) a slevu za umístění dítěte (§ 35bd). Pole jsou stejná jako
[do roku 2023](#rok-2023). Pro roky 2024 až 2026 je model odmítne, protože tehdy zákon tyto slevy neznal.

`osobni.student` potvrzuje, že se poplatník soustavně připravuje na budoucí povolání, nejdéle do dovršení 26 let.
U prezenčního doktorského studia je to do 28 let. Do `osobni.mesiceStudia` patří měsíce, na jejichž začátku podmínky
platily. Kdo 10. dubna dovrší 26 let, uvede leden až duben.

Do `osobni.skolkovne` zapište za každé dítě výdaje za umístění v uznaném zařízení. Sleva na jedno dítě je nejvýše
minimální mzda. V jedné domácnosti ji za dítě uplatní jen jeden z rodičů. Když dítě žije ve více domácnostech, strop se
mezi ně rozdělí:

- `pocetDomacnosti` vydělí strop počtem domácností,
- `dohodnuteMaximum` je vaše částka z písemné dohody. Částky všech rodičů musí dát dohromady minimální mzdu.

```alenka
verze 1
rok 2027
varianta "Dvě děti, starší ve střídavé péči"
    zamestnani = 800 000
    osobni.skolkovne:
        - vydaje = 20 000
          pocetDomacnosti = 2
        - vydaje = 18 000
varianta "S písemnou dohodou" z "Dvě děti, starší ve střídavé péči"
    osobni.skolkovne:
        - vydaje = 20 000
          dohodnuteMaximum = 17 430
        - vydaje = 18 000
```

Slevu na studenta lze uplatnit i u zaměstnavatele, `student` proto patří také do měsíční mzdy. Školkovné se uplatní až
za celý rok. [Slevu na evidenci tržeb](prijmy.md#sleva-na-evidenci-tržeb) najdete u samostatné činnosti.

## Rok 2023

Stejný zápis platí i pro roky 2020 až 2022. Limit školkovného určuje minimální mzda daného roku.

Slevu na manžela ve společné domácnosti lze uplatnit i bez dítěte do tří let. Zadejte
`osobni.manzel` a vlastní příjem manžela za rok. Nekombinujte obě volby manžela.
`student` potvrzuje splnění podmínek studia. Bez `mesiceStudia` platí po celý rok.
V měsíční mzdě potvrďte studium pro daný měsíc. U školkovného uveďte za každé dítě
zvlášť zaplacenou částku za umístění v uznaném zařízení bez stravného. Uplatnit ji může
jen jeden člen společné domácnosti, v roce 2023 nejvýše 17 300 Kč za dítě.

```alenka
verze 1
rok 2023
varianta rodina
    zamestnani = 800 000
    osobni.manzel = ano
    osobni.prijemManzela = 40 000
    osobni.student = ano
    osobni.mesiceStudia = [1, 2, 3]
    osobni.skolkovne = [20 000, 6 000]
    odpocty.penze = 28 000
    odpocty.zivotniPojisteni = 9 000
```

Uveďte částky způsobilé k odpočtu podle potvrzení. Model použije pro každý produkt
vlastní strop 24 000 Kč. Společné pole `sporeni` používejte až od roku 2024.
Při změně roku tyto starší údaje odstraňte a nárok posuďte znovu.

## Odpočty

Následující pole patří do objektu `odpocty`. Například `{"dary":10000,"uroky":48000,"urokyMesicu":12}`
představuje vlastní poskytnuté dary a úroky za celý rok. Do `dary` patří i bezplatný odběr krve nebo jejích složek za
3 000 Kč a odběr orgánu nebo krvetvorných buněk za 20 000 Kč ([§ 15 odst. 1](../../sources/esbirka/sb-1992-586/2026-08-01.md#-15)). [Přijaté dary](ostatni.md#přijaté-dary) patří do
`ostatni`.

### Úroky z úvěrů na bydlení

Za rok 2020 sečtěte všechny úroky do `uroky` a uveďte počet měsíců `urokyMesicu`. Můžete použít
i dvojici `urokyStare` a `urokyStareMesicu`. Obě dvojice v tomto roce nekombinujte. Roční limit je 300 000 Kč.

Od roku 2021 jsou `uroky` a `urokyMesicu` úroky a měsíce placení pro bytové potřeby obstarané od 1. 1. 2021 (150 000 Kč
ročně). U dříve obstarané bytové potřeby a jejího kvalifikovaného refinancování zadejte `urokyStare` a
`urokyStareMesicu` (300 000 Kč ročně).

Každý limit se krátí na dvanáctiny. Při souběhu lze celkem uplatnit až 300 000 Kč za domácnost.
[Metodika Finanční správy, příklady souběhu](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf)

Před zadáním úroků ověřte financovanou bytovou potřebu, vlastnictví či členství a trvalé bydlení osob podle
§ 15 odst. 3 až 5. Při smíšeném užití zadejte poměrnou část připadající na bydlení. U úvěru bytového
družstva patří do úhrnu částka zaplacená členem připadající na jeho podíl. Při spoluvlastnictví podílu nebo
společném jmění uplatňuje odpočet jedna osoba nebo všechny stejným dílem.

Úroky zadávejte v uznatelné výši za celou domácnost. Při jediném uplatňujícím se použije celý přípustný
odpočet. Při dělení zadejte také `urokyPodilPoLimitu`, svůj podíl po omezení za domácnost. U jedné smlouvy
uplatňuje odpočet jediný zletilý účastník nebo všichni rovným dílem. Při 200 000 Kč úroků z nového úvěru a
dvou účastnících s rovným dílem uvede každý `{"uroky":200000,"urokyPodilPoLimitu":75000}`.

### Spoření na stáří

Do `sporeni` patří daňově způsobilá část příspěvků z potvrzení poskytovatelů. U dotčených penzijních
produktů se posuzuje každý měsíc a část nad hranicí pro nejvyšší státní příspěvek (§ 15 odst. 7). Například
potvrzených 18 000 Kč na spoření a 9 000 Kč na podporované pojištění dlouhodobé péče zadejte jako 27 000 Kč.
Limit 48 000 Kč platí společně.

## Manžel a děti

Pole `osobni.deti` obsahuje seznam dětí. Při zápisu `[false, true]` se pořadí určí podle místa v seznamu. Druhé dítě má
v tomto příkladu průkaz ZTP/P. Objekt `{"poradi": n, "ztpp": b}` určí pořadí dítěte v domácnosti, které rozhoduje o
částce i tehdy, když si rodiče děti rozdělí (§ 35c odst. 1). Pořadí musí být kladné a v každém měsíci jedinečné. Samotné
druhé či třetí dítě lze zadat objektem. Druhé a další pořadí uveďte jen v měsících, kdy v domácnosti vyživujete aspoň
tolik dětí. Model to nekontroluje. Které dítě je první a které další, zákon neurčuje, nemusí jít o pořadí podle věku.
Zvýhodnění na dítě s průkazem ZTP/P se zdvojnásobí, vyplatí se proto dát mu nejvyšší pořadí.

### Měsíce nároku

U manžela zadejte vedle potvrzení ostatních podmínek `osobni.mesiceManzela`. U dítěte lze zadat např.
`{"poradi":1,"mesice":[7,8,9,10,11,12]}`. Měsíce se číslují od ledna jako 1. Vynechaný seznam znamená celý
rok, prázdný žádný měsíc. Stejné pořadí lze použít v různých měsících.

Vlastní slevu na invaliditu omezí `osobni.mesiceInvalidity`, na průkaz ZTP/P `osobni.mesiceZtpp`. Počítají se měsíce, na
jejichž začátku jste nárok měli. Důchod přiznaný 10. června tak dá slevu až od července (§ 35ba odst. 3).

Příjem manžela se testuje za celý rok. Při narození 15. července náleží za červenec až prosinec na první
dítě 7 602 Kč a na manžela od srpna 10 350 Kč. Při narození 1. července lze za splnění ostatních podmínek
uplatnit i červenec na manžela, tedy 12 420 Kč.

Slevu na manžela uvádí tabulka v řádku `sleva na manzela § 35bb`, je-li u některé varianty potvrzeno
`manzelSDitetemDo3`. Do roku 2023 jde o řádek `sleva na manzela § 35ba` a pole `osobni.manzel`.

`manzelSDitetemDo3` potvrzuje v uplatněných měsících soužití s manželem (včetně partnera podle § 21e odst.
3) a vyživovaným dítětem poplatníka do tří let. U vnuka vyžaduje § 35bb odst. 3 péči nahrazující péči
rodičů. `prijemManzela` je zákonný vlastní příjem za rok po výlukách v § 35bb odst. 4, například po
vyloučení rodičovského příspěvku.

Peněžitá pomoc v mateřství se započítává. Dávka patří do roku, ve kterém byla vyplacena, i když náleží za předchozí
prosinec ([1 Afs 375/2019-37](https://www.zakonyprolidi.cz/judikat/nsscr/1-afs-375-2019-37)). Příznaky ZTP/P potvrzují zákonný nárok na průkaz příslušné osoby.

`deti` zahrnuje jen vyživované děti podle § 35c odst. 6 v jedné domácnosti v EU/EHP. Totéž dítě může za
stejný měsíc uplatnit jen jeden poplatník. U vnuka musí jeho rodičům chybět dostatečný příjem k uplatnění
nároku. Zletilé dítě do 26 let musí splnit podmínky přípravy na povolání či zdravotních překážek a nesmí mu
být přiznán invalidní důchod třetího stupně. `invalidita` potvrzuje přiznaný invalidní důchod nebo
příslušnou zákonnou alternativu, včetně souběhu se starobním důchodem (§ 35ba odst. 1 písm. c a d).
