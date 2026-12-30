# Co je potřeba zjistit

Uživatel může přijít s hotovým souborem, několika větami nebo jen změnou proti minulému roku.
Při výběru otázek vycházej z toho, zda by jiná odpověď mohla ovlivnit požadovaný výsledek.
Příklady rozhovorů s ověřenými syntetickými částkami jsou v `doc/pribehy.md`.

## Návrat ke složce po roce

1. Začni u dokumentu, který uživatel označil jako výhled nebo skutečnost. Zjisti z `ukaz` a `prevzato`,
   odkud jednotlivé roky přebírají údaje. Pokud výpočet čeká na otazníky, začni příkazem `otazky`.
2. Na vybrané řadě nebo pojmenované variantě projdi `otazky --json`. Stejný údaj ze společného
   podkladu stačí ověřit jednou. U otevřeného odhadu sděl, na jakém předpokladu výsledek stojí.
3. V [příběhu živnostníka](../../../examples/denik/README.md) zůstal dotaz na dar v prosincovém plánu.
   Výhled už přebírá potvrzenou skutečnost. Na starý dotaz se při uzavření roku znovu neptej.
4. Při srovnání řekni, zda jde o původní plán nebo jeho pozdější úpravu. `porovnej` porovnává s přímým
   základem. Pro dvě vzdálenější varianty použij `spocitej` se dvěma volbami `--varianta` a stejným `--ucel`.

## Chybějící údaj

- „Nic jsem nezaplatil“ může znamenat známou nulu. „Částku zatím nemám“ zapiš jako `?` na pravé
  straně potřebného přiřazení. Je-li znám zdroj, použij třeba `odpocty.uroky = ? zdroj "Banka"`.
- Odhad od uživatele zapiš jako `~36 000 Kč`. K potvrzené hodnotě lze přidat `zdroj "Banka" potvrzeno 2027-01-12`.
  Datum potvrzení zjisti od uživatele nebo z jeho podkladu. Pokud ho neznáš, vynech ho.
- Pole mimo řešenou otázku lze vynechat, pokud rozumíš jeho výchozí hodnotě. Pokud uživatel
  chce znát jen roční daň, nepotřebuješ všechny již zaplacené zálohy. Bez nich nevyčísluj doplatek.
- Pokud chybí podstatný údaj a uživatel chce prozkoumat rozsah, nech ho vymezit možné hodnoty.
  Použij pro ně pojmenované hypotézy. S `--varianta` lze zvolit i potomka, který doplnil otazník předka.
- Pokud si odporuje próza a vstup, ukaž obě místa a ověř, co je aktuální. Nepřepisuj automaticky
  dřívější skutečnost dnešním odhadem.

## Podnikání

Když se uživatel ptá, kolik mu zůstane po odvodech, vyber jen chybějící údaje. Související otázky spoj.

- Jakou činnost děláte a co myslíte paušálem? Uplatňujete výdaje procentem, nebo platíte paušální daň v určitém pásmu?
- Kolik vám skutečně přišlo a kolik jste za podnikání zaplatili bez daně a pojistného?
- Šlo celý rok o hlavní činnost? Pokud ne, ve kterých měsících byl souběh nebo výjimka?

Daňové výdaje a zaplacené peníze veď odděleně. Při změně tržeb měň `tok.prijato`, jen pokud se změnil
skutečný příjem peněz. Zkontroluj, zda nová zakázka změnila i náklady.

U pojistného rozlišuj měsíce hlavní a vedlejší činnosti, doby bez minima a výjimky.
Vynechané skupiny pojistného mohou znamenat, že se příslušné pojistné vůbec nespočítalo.
Při přechodu mezi režimy ověř i jednorázové údaje a podmínky, které přebírá model ze vstupu.

## Zaměstnání, domácnost a investice

U opcí, futures a CFD nejprve vysvětli [rozsah výpočtu](../../../doc/vstup/ostatni.md#deriváty).
U opcí a futures nabídni [převod výpisu](vypisy.md) a [kontrolu plnění](../../../doc/kontrakty.md).
Vyžádej jen potřebné řádky bez identifikátorů účtu. Odliš převod práva od zániku a definitivní platbu od blokace.
Ověř celý zbytkový druh, kryptoaktiva a tok. Odstraň duplicitní ruční součty a pohyby. Porovnej všechny použitelné
větve přes `vyklady --ucel dan --obe-korekce`. Při [přelomu let](../../../doc/kontrakty.md#přelom-let)
ukaž roční změny i celkový dopad. Pokud původní posouzení prémie není doložené, pole vynech,
ukaž hypotézy a připomeň kontrolu přiznání. Starý snímek zachovej.
Při [vypořádání akciemi](../../../doc/kontrakty.md#vypořádání-akciemi) ověř ID a počet akcií,
připsání, přiřazení a případný budoucí převod. Započtení prémie zkontroluj v každé větvi právě jednou.
Samostatně označ modelové pokusy. Při vynechané pozici ukaž dílčí tok a důvod.
Výběr větve eviduj zvlášť se zdrojem.

Má uživatel posouzené zdanitelné příjmy a výdaje jednoho druhu za daný rok? Teprve po potvrzení druhu,
roku, osvobození a souvisejících výdajů použij `ostatni.derivaty.prijmy` a `ostatni.derivaty.vydaje`.
Čistý výsledek ani výpis nestačí. Nepřiřazuj sám náklady mezi roky ani prémii do ceny akcií.
Nežádej celý výpis. Výsledek derivátů nikdy nevkládej do `ostatni.cpBezTestu` ani do nákladů cenných papírů.
Chybí-li posouzení, nabídni oddělitelnou část, například dividendy a obchody nezávislé na vypořádání opce.
V plánu i odpovědi pojmenuj vynechané obchody. Z dílčího výpočtu nevyvozuj celkovou daň ani doplatek.

Jestli zbývá posoudit pouze seskupení, ověř, že dvě vymezené skupiny mají v obou hypotézách stejné
zdanitelné příjmy i výdaje, nepřekrývají se a nesdílejí druh s jinými příjmy. Pro jednotlivce v jednom
roce 2020–2027 zapiš [obě skupiny](../../../examples/scenare/vyklady.md) bez `volbaVykladu` a bez
`ostatni.derivaty`. Spusť `./alenka vyklady CESTA.md --ucel dan --striktni --obe-korekce --json`.
Při návratu využij [snímek porovnání](../../../doc/podklady.md#snímek-porovnání-výkladů).

Začni dopadem na otázku uživatele. Ukaž rozdíl v dani, zůstatcích ztrát a zvlášť vliv korekcí.
Popiš předpoklady i nepočítané možnosti z `pouziteVyklady`. Když se může změnit i osvobození či přiřazení
k jiným příjmům, vyžádej posouzení. Shoda částek v těchto dvou větvích sama nerozhoduje o volbě výplaty.
V propojeném plánu zadej skupiny u jedné osoby. Při rozhodování o mzdě nebo podílech použij
[průzkum výplat](spolecnik.md#když-je-otevřené-seskupení-opcí).
Případnou volbu ulož jen na přání uživatele se zdrojem. Hypotézy nelze exportovat do EPO.

U potvrzených zahraničních dividend jednotlivce nabídni [výpis brokera](../../../doc/vstup/prijmy.md#výpis-brokera)
v Markdownu nebo místním CSV. Stačí potřebné řádky bez osobních údajů. Ověř stát zdroje, hrubou částku,
srážku v téže měně, kurz a jeho jednotky, metodu za rok, použití prostého zápočtu a smluvní limit.
Obě volby porovnej změnou `investicniVypis.zaklad`. Odvozené součty už ručně nepřidávej.
U [osoby v propojeném plánu](spolecnik.md#když-má-společník-soukromý-výpis) připoj výpis přímo k ní.
Původ řádku pak hledej přes `odvozeno` a `puvod` příslušné varianty.

U [spárovaných prodejů akcií](../../../doc/vstup/prijmy.md#spárované-prodeje-akcií) ověř přímé nabytí,
prodanou část, cenu nákupu, tržbu, poplatky, příslušné kurzy a zahrnutí všech brokerů. Nevybírej sám
prodané kusy. Akcie vázané na opci sleduj přes ID dávky v `investicniVypis.kontrakty`. Do běžných prodejů
je znovu nevkládej. Zastav se u nejasné vazby, přeměny, zahraniční srážky či nepřiřazených výdajů.
Převzaté částky dohledáš přes ID v `broker.prodeje` a `broker.puvod` v dokladu.

U zápočtu směr zaokrouhlení nevybírej za uživatele. Má-li přepočet na haléře, u výpisu vynech
nepotvrzené položky `investicniVypis.potvrzeni`. U [ručního seznamu](../../../doc/vstup/prijmy.md#porovnání-celých-korun)
použij `prijemPresne` nebo `danPresne` místo odpovídající celé částky. Při `vydajePresne` zadej
`prijemPresne` před výdaji. Smluvní limit neodečítej od zahraniční daně předem.

V `otazky` odliš `otevreneVyklady` od `chybi`. Spusť `vyklady --ucel dan --striktni --obe-korekce --json`.
Ukaž `zapocet`, `danPoBonusu` a které postupy vyšly shodně. Změnu koeficientu vysvětli zvlášť.
Pro běžný výpočet nebo EPO si nech za stát a základ potvrdit celé Kč se zdrojem. Hypotézy neukládej
jako potvrzené částky, ani když vyjde stejná daň.

Roční `zamestnani` stačí pro řadu otázek k dani. Pro výpočet pojistného zaměstnance potřebuješ měsíční
mzdy a relevantní informace k minimu. Pro DPČ, souběhy a část měsíce použij
[`prace`](../../../doc/vstup/prijmy.md#více-vztahů-a-dpč). Ověř plátce, data, prohlášení a uplatnění slev.
Tento rozpis nahrazuje `zamestnani`, `mzdyPoMesicich` i `dpp`. U přeplatku pojistného rozlišuj nárok
a skutečnou vratku. Pro doplatek daně zkontroluj sražené zálohy podle potvrzení.

Seznam `osobni.deti` obsahuje
u jednoduchých hodnot příznak ZTP/P, takže `[ne, ne]` označuje dvě děti. Ověř pořadí,
měsíce a rozdělení mezi rodiče.

Od roku 2027 se zeptej i na [studium a školkovné](../../../doc/vstup/rodina.md#rok-2027). U dítěte ve více domácnostech
zjisti jejich počet nebo částku z písemné dohody. Podnikatele se zeptej, zda v tomto roce
[poprvé zaevidoval tržbu](../../../doc/vstup/prijmy.md#sleva-na-evidenci-tržeb).

U úroků ověř režim úvěru, období, podíl domácnosti a způsobilou část úroků podle podkladu uživatele.
U prodeje se ptej na celoroční úhrny, délku držby a pořizovací náklady. Prodejní cena a zisk jsou různé údaje.
Při skoku ve výsledku se podívej na řádky osvobození a základu, které změnu způsobily.

## Více příjemců

U [manželů](../../../doc/propojene-scenare.md) zjisti členy domácnosti, oprávněné rodiče a měsíce nároku.
Ověř, zda chtějí porovnat daň celé rodiny, nebo kolik zbude konkrétnímu členovi.
U [společníka více firem](spolecnik.md) vyjasni, jakou částku má dostat sám a kolik firma rozdělí všem.
U [fondu a holdingu](../../../doc/fond-a-holding.md) ověř skutečného příjemce, termíny, podmínky
osvobození a původ majetku. Přijetí peněz firmou nebo fondem samo nezvyšuje osobní příjem.

## Čas

Pro dvě srovnatelné situace podle pravidel dvou let použij samostatné roční dokumenty se společným podkladem.
Pro skutečné pokračování použij `roky`. Před odvozením dalšího roku projdi přenášená pole, zejména příjmy,
rodinné okolnosti a prodeje, které se nemusejí opakovat. Příkaz `rok 2027` bez `z 2026` v řadě začíná
nové zadání, ale přenos výsledků z předchozích let zůstává zapnutý. Pokud se částky mění jen do budoucna,
uchovej dřívější období. Vždy rozlišuj odhad příjmů uživatele a odhad parametrů modelu.
