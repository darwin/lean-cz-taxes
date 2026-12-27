# Daň z příjmů s.r.o. (DPPO)

<!-- overit -->
```bash
model/.lake/build/bin/alenka-model dppo examples/dppo.json
python3 -B tools/payment_calendar.py examples/dppo.json --dppo
```

[Ukázková firma](../examples/dppo.json) má za duben 2026 až březen 2027 účetní zisk 1 000 000 Kč.
Za reprezentaci přičte 25 000 Kč a za pozdě uhrazené pojistné dalších 10 000 Kč. Účetní odpis serveru
20 000 Kč nahradí daňovým odpisem 40 000 Kč. Po odečtení starší ztráty 100 000 Kč zbývá základ
915 000 Kč a daň 192 150 Kč. Ze záloh už zaplatila 120 000 Kč. Doplatek 72 150 Kč je splatný v pondělí
2. srpna 2027. Další zálohy jsou po 48 100 Kč.

## Vstup a výsledek

Povinná pole jsou `druh` s hodnotou `sro`, `rezident` s hodnotou `true`, data `od`, `do` včetně krajních dnů
a účetní `vysledek` před daní se znaménkem v celých Kč. Podporujeme začátek v letech 2020–2027,
kalendářní a hospodářský rok a kratší přechod při změně roku, vždy celé měsíce. Firma založená během roku zadá celý
první rok od 1. ledna a do `mesicuPrijmu` počet měsíců od vzniku. Kratší `od` slouží jen pro změnu účetního období.
Sazbu daně určuje počátek období. Při začátku v roce 2023 činí 19 % i v hospodářském roce končícím v roce 2024. Výstupem
je JSON. Odděluje výsledek `poUpravach`, `odecetZtrat`, `zaklad`, částku `zaokrouhleno` na tisíce Kč dolů a daň z
obecného (`danObecna`) i samostatného základu (`danSamostatna`). Pole `dan` je jejich součet. Zlomek má pole `citatel` a
`jmenovatel`.

## Úpravy účtovaného výsledku

Každá položka seznamu `polozky` má jedinečné `id`, nezápornou `castka` v Kč a `duvod`.
Výnos nebo náklad už je zaúčtován. Kladná úprava zvýší základ.

| Důvod | Zacházení |
| --- | --- |
| `vynos`, `naklad` | Zdanitelný výnos či uznatelný náklad zůstane bez změny. |
| `mimoPredmet`, `osvobozeno`, `srazka`, `samostatnyZaklad` | Odečte se výnos mimo předmět, osvobozený, zdaněný konečnou srážkou nebo zahrnutý do samostatného základu. U posledního se navíc vypočte daň 15 %. |
| `souvisejici` | Přičte se související náklad. Pole `vynos` odkazuje na ID vyřazeného výnosu. |
| `reprezentace`, `pokuta` | Přičte se nedaňová reprezentace či veřejnoprávní pokuta. |
| `smluvniPokuta`, `pojistneFirmy`, `pojistneSrazene` | Smluvní sankce má být zaplacena do konce období, pojistné firmy a sražené zaměstnanci do konce následujícího měsíce. |

Důvod `smluvniPokuta` použijte i pro úroky ze zápůjčky od člověka, který nevede účetnictví, třeba od společníka. Také ty
jsou nákladem, jen když jsou zaplacené (§ 24 odst. 2 písm. zi)).

U posledního řádku uveďte den `zaplaceno` nebo `neuhrazeno: true`. Pro pozdější vypořádání uveďte
stejné ID, částku, důvod, den platby a `puvodniKonec` období přičtení. Odpočet se projeví jen v období
pozdní platby. Vyúčtované části placené v různé dny veďte odděleně.

## Majetek

Každá karta v `majetek` má vlastní `id`, datum `zarazeno`, druh `vec`, `stavba` či `m1`, doložené
`zatrideni`, číslo `skupina` od 1 do 6, příznak použitelnosti `nadRok`, pořizovací cenu `cena`,
případné vedlejší výdaje `vedlejsi`, `ucetniOdpis` a metodu `rovnomerna` či `zrychlena`.
U nové movité věci musí vstupní cena přesáhnout 80 000 Kč a použitelnost jeden rok.
U nezpůsobilé věci zůstane původní účetní náklad. Model nepřidá druhý odpis.

U starší karty přeneste z výstupu `dalsi` cenu již včetně vedlejších výdajů, součet `odepsano`,
počet `let` odpisování z dané ceny, příznak `zvysenaCena` a u M1 také `uznano`.
Předešlé vedlejší výdaje a zhodnocení už znovu nepřičítejte. V daném období můžete uvést
`prerusit`, dokončené technické `zhodnoceni` včetně dobrovolně zařazeného nebo datum
`vyrazeni` při prodeji či likvidaci a `ucetniZustatek`. Model ukáže daňový odpis, uznanou část,
zůstatkovou cenu a její uplatnění. Zhodnocení dokončené v prvním roce odpisování je součástí vstupní ceny a odpisuje se
sazbou prvního roku ([§ 29 odst. 1 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-29)). Sazba pro zvýšenou cenu platí až pro pozdější.

U M1 skupiny 2 se limit 2 000 000 Kč použije až u pořízení od začátku prvního období započatého
v roce 2024. Předpokládáme stálý počátek hospodářského roku a pořízení ke dni zařazení.
U metody `mimoradna` potvrďte `prvniOdpisovatel`. Při pořízení v letech 2020 až 2023 se první skupina
odepisuje 12 měsíců, druhá 24 měsíců v poměru 60 a 40 %. Od roku 2024 u nových karet potvrďte
také `bezemisni`. Odpis začíná měsíc po zařazení. Zhodnocení má vlastní kartu s běžnými odpisy.

Pokud se na takové auto vztahuje limit 2 000 000 Kč, zadejte u karty zhodnocení druh `m1` a do pole `cenaVozidla`
vstupní cenu auta. Zhodnocení pak převezme jeho poměr (§ 30e odst. 5). U auta za 3 000 000 Kč a zhodnocení
za 300 000 Kč činí v prvním roce rovnoměrný odpis 33 000 Kč a uznaná část 22 000 Kč. **Bez `cenaVozidla`
by karta zhodnocení čerpala vlastní limit a uznal by se celý odpis.**

## Přenos ztráty

Do `ztraty` vložte dřívější období s daty `od`, `do`, pořadím `poradi` (1 pro nejbližší předchozí rok),
částkami `stanovena`, `pouzito` a `pozadovano`. Rozhoduje pořadí seznamu. Zůstatek se přenese
nejvýše do pátého následujícího zdaňovacího období. `vzdani` vylučuje uplatnění dopředu.
V obou směrech doložte změnu vlastníků objektem `zmena`. Uveďte procenta `kapital` a `hlasy`,
případné `ovladnuti` a nejnižší prokázaný podíl tržeb ze stejné činnosti `stejnaCinnost` v procentech.
Sečtěte všechna nabytí od konce období ztráty do konce období, kdy ji uplatníte (§ 38na odst. 1). Počítají se jen
osoby, které se na firmě účastní přímo.
Vynechání objektu znamená beze změny. Při podstatné změně bez doložení výjimky odpočet neproběhne.

Vzniklá ztráta ještě není pravomocně stanovená. Teprve po zadání `stanovenaZtrata` lze uplatnit
odpočet `zpet` za dvě předchozí období do souhrnných 30 milionů Kč. Každý záznam má `od`, `do`,
`poradi`, tehdy volný `zaklad` před zaokrouhlením a `pozadovano`. Při současném podání
(`soucasne: true`) se žádosti ukážou už před stanovením, bez snížení daně do stanovení (§ 38zh).
`ztraty.dostupna` je jediný zbytek k přenosu dopředu. Při vzdání se práva je nulový.

## Vyúčtování a výplata

- `podani` připouští `radne` (výchozí), `elektronicky`, `poradce` a `audit`. Den `podano` rozhodne,
  zda firma podala už v základní lhůtě. Bez data se předpokládá využití zvolené lhůty.
  Kratší přechod má zvláštní tříměsíční lhůtu. `dalsiPodani` určí lhůtu za následující celý rok.
- `predchoziDan` je poslední známá povinnost před změnou, výchozí nula. U zkráceného období a u firmy založené během
  roku upřesněte `mesicuPrijmu`, zálohy se počítají z daně přepočtené na dvanáct měsíců. Samostatný základ do záloh
  nevstupuje. `zalohy` obsahují `splatnost`, `zaplaceno` a `castka`. `zapoctenaSrazka` je doložená částka k zápočtu. Ve
  výstupu `vyuctovani` znamená kladné `saldo` doplatek, záporné přeplatek. Částku k úhradě najdete v `doplatek`,
  splatnost v `lhuta.den` a kalendář záloh v `zalohy`.
- Bez další volby `dppo` ponechá vše ve firmě, [srovnání mzdy a podílu](plany.md#výplata-ze-sro)
  vyplatí celý dostupný zisk. Obě rozhraní i `tools/legal_form.py` přijmou stejná pole
  `polozky`, `majetek`, `ztraty`, doložený strop `kRozdeleni` a volbu `vyplatitNejvyse`.
  Výstup `dppo` ukazuje v `kRozdeleni` dostupnou část zisku po dani omezenou zadaným stropem.
  Hrubá výplata `vyplaceno` nepřesáhne ani tuto částku, ani `vyplatitNejvyse`. V [propojených letech](vstup/roky.md) se ze staršího
  zisku přenáší pouze nevyplacený zůstatek. O rozdělení zisku právě skončeného období se rozhoduje samostatně. Od
  `vyplaceno` odečtěte `srazka` pro čistou částku společníka. Ve firmě zbude `ponechano`. Při zisku milion Kč bez úprav
  zbude po dani 790 000 Kč. Se stropem 600 000 Kč a výplatou 500 000 Kč zůstane firmě 290 000 Kč a společník dostane po
  srážce 425 000 Kč. Přičtení reprezentace 100 000 Kč zvýší daň o 21 000 Kč a o tutéž částku sníží zisk po dani.

[Hranice modelu](hranice-modelu.md#daň-z-příjmů-právnických-osob) · [Pravidla DPPO](../model/CzLaw/Zdp/Dppo/Model.lean) · [Odpisy](../model/CzLaw/Zdp/Odpisy/Model.lean)
