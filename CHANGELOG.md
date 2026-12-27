# Změny pro uživatele

## Připravujeme 2027.1

V Alence si můžete porovnat třeba dvě varianty výdajů OSVČ, rozdělení zvýhodnění na dítě
nebo výplatu zisku ze dvou firem. Uvidíte, která změna rozhodla a z jakých pravidel výpočet vychází.

- **V [galerii](doc/galerie.md)** najdete šest ukázek se smyšlenými údaji. U každé je snímek zprávy
  a příkaz, kterým si ji můžete vytvořit na svém počítači.
- **Pro vlastní výpočty** stáhněte zdroje Alenky. [Instalaci](doc/rychly-start.md#instalace)
  můžete svěřit [svému agentovi](README.md#s-vlastním-agentem). Potřebujete Python 3.9 nebo novější
  a `elan`. Alenka se sestaví místně příkazem `./alenka sestav`.
- **Pro první porovnání** spusťte `./alenka porovnej examples/scenare/osvc.md`. Pro vlastní situaci
  si [založte scénář](doc/podklady.md#začněte-šablonou) mimo složku projektu. Vlastní plány ani výstupy
  nezveřejňujte. [Chybu popište na smyšleném příkladu](CONTRIBUTING.md#jak-nahlásit-chybu).

**Rozsah je pro každou oblast jiný.** V [přehledu](README.md#co-model-pokrývá) najdete dostupné výpočty
i omezení podle roku. Lean ověřuje vlastnosti modelu. Správnost podkladů a použitelnost pravidel na svůj případ
posuďte zvlášť. [Kdy se na výsledek mohu spolehnout?](doc/spolehlivost.md)

Při [aktualizaci](doc/rychly-start.md#aktualizace) z dřívějšího vývoje přejděte na příkaz `./alenka`
a model sestavte znovu. [Zápis scénářů](doc/scenare.md#verze-zápisu) zůstává ve verzi 1.

## 27. prosince 2026

### Slevy od roku 2027

- Pro rok 2027 spočítáte [slevu na studenta a školkovné](doc/vstup/rodina.md#rok-2027), také když dítě žije ve dvou
  domácnostech nebo se rodiče písemně dohodli na rozdělení. Sleva na studenta sníží i měsíční zálohu ze mzdy.
- Podnikatel může uplatnit jednorázovou [slevu na evidenci tržeb](doc/vstup/prijmy.md#sleva-na-evidenci-tržeb)
  za rok, ve kterém tržbu podle nového zákona zaevidoval poprvé.

### Od šablony k výsledku

- Agent si může [ověřit verzi Alenky](doc/rychly-start.md#kontrola-instalace) už před sestavením modelu.
  Po [kontrole scénáře](doc/scenare.md#příkazy) najde v JSON i název příkazu pro navazující výpočet.
- Šablony se zaměstnáním pro rok 2020 se ptají také na povinné pojistné z potvrzení zaměstnavatele.
- Ve [zprávě o průzkumu](doc/nastroje.md#zpráva-o-průzkumu) propojeného plánu vidíte výsledek hned nad přepínači.
  Z voleb přejdete přímo na částky za jednotlivé osoby a firmy. Na úzkém displeji má každá částka vlastní popisek.
- Když varianta nesplní podmínky paušální daně, výsledek nese označení **Zdaněno běžně**
  a [vysvětlí proč](doc/vstup/pausalni-rezim.md#paušální-režim).

### Návrat k plánu po aktualizaci

- [Agentovi můžete zadat přepočet původního snímku](doc/s-agentem.md#změna-plánu).
  [Stručné porovnání](doc/podklady.md#stručné-porovnání-pro-agenta) ukáže obě částky vedle sebe
  a změny v přiložených důkazech uvede zvlášť.
- Nové snímky uchovávají i verzi Alenky. Starší snímky lze dál přepočítat i bez tohoto údaje.

### Nástroj se jmenuje Alenka

- Příkaz `./berne` se nově jmenuje `./alenka` a výpočetní program `alenka-model`. Po aktualizaci spusťte
  `./alenka sestav` a znovu zapněte [doplňování příkazů](doc/rychly-start.md#doplňování-příkazů).
- Bloky scénářů mají značku `alenka`. Vaše soubory se značkou `berne` nebo `dane`
  [fungují dál beze změny](doc/scenare.md#verze-zápisu).
- [Proč Alenka a co se nemění](doc/rozhodnuti/0073-2026-12-27-alenka.md)

## 26. prosince 2026

### Od první šablony k ověřenému výsledku

- [Nové šablony](doc/podklady.md#začněte-šablonou) pomohou s nájmem, prodejem cenných papírů při zaměstnání,
  tuzemskou službou v DPH a daní z bytu. [Příklad nájmu](doc/spolehlivost.md) ukazuje, kdy lze
  porovnat roční daň a co ještě chybí k výpočtu čistého toku.
- Při překlepu dostane i [agent](doc/s-agentem.md) v [JSON](doc/scenare.md#příkazy) návrh opravy, pokud je jednoznačný.
  Pro rozpracovaný plán nebo jiný druh vstupu může Berně doporučit další příkaz.
- [Přehledy v terminálu](doc/scenare.md#výstup-v-terminálu) se i u DPH a nemovitostí přizpůsobí šířce okna.
  V každé HTML zprávě najdete [verzi Berně a otisk zdrojů modelu](doc/nastroje.md#jak-poznat-verzi-modelu).
- Úplné výpočty a zprávy s citacemi jsou rychlejší. Při hledání hranic pro více pravidel nad stejným
  polem se společné výpočty provedou najednou.

### Instalace s agentem

- [Jedním zadáním](README.md#s-vlastním-agentem) můžete agentovi svěřit sestavení Berně ze zdrojů
  i první porovnání na smyšleném příkladu. [Aktualizace](doc/rychly-start.md#aktualizace) zachovává vlastní scénáře.
- [Diagnostika](doc/rychly-start.md#kontrola-instalace) rozliší chybějící nástroje, první stažení Leanu
  a nesoulad verzí. Když elan potvrdí výběr jiné verze, nové sestavení se zastaví.

### Interaktivní galerie

Do [galerie](doc/galerie.md) přibylo šest ukázek Berně včetně porovnání výdajů OSVČ a pracovního přiznání.

### Soukromé zprávy a výběr ke sdílení

- [Výběr ke sdílení](doc/nastroje.md#výběr-ke-sdílení) obsahuje jen vybrané výsledky. Tisk pro konzultaci
  uvádí u vynechaných variant jen jejich počet. Běžná HTML zpráva upozorní na skryté údaje.
- U výsledku rozlišíte [odhad, výklad, neověřenou korekci a neúplný rozsah](doc/scenare.md#stačí-údaje-pro-moji-otázku).
  Při uložení do repozitáře dostanete [upozornění](doc/scenare.md#příkazy) v textovém potvrzení.

### Kontrola sestavení před výpočtem

- `berne` odmítne počítat, když sestavený program neodpovídá zdrojům, katalogu polí nebo platformě.
  [Jak obnovit sestavení](doc/rychly-start.md#instalace)
- [Snímek](doc/vystup.md#co-obsahuje-snímek) sleduje i změny stylů a skriptu průzkumu v HTML.

### Paušální režim při porovnání

- Rozdíl mezi ročními odvody a paušálními zálohami vysvětlí také `porovnej`, průzkum a propojený plán.
  [Která částka vstupuje do pořadí](doc/vystup.md#paušální-režim-a-zálohy)

### Kratší zápis variant

- `+=` a `-=` změní zděděnou částku o rozdíl nebo podíl a datum o dny, měsíce či roky. Po opravě základu se přepočtou
  i varianty, `ukaz` u nich uvede obě místa. [Jak změnu zapsat](doc/scenare.md#změny-proti-základu)
- Kvůli jednomu měsíci už nemusíte opisovat celý seznam. Řádek vyberete podmínkou, třeba
  `atelier.mzda.jan[mesic = 7..12] += 5 000 Kč`. Položky přidáte pomocí `+:` a uberete pomocí `-:`.
  [Změny v seznamu](doc/scenare.md#změny-v-seznamu)
- Stejnou hodnotu nebo změnu lze zapsat pro víc polí najednou, například `osvc.zivnost, tok.prijato += 200 000 Kč`.
- Hotové změny spojíte do jedné varianty, třeba `varianta "Obojí" z "Současný stav" + "Nová zakázka" + "Vyšší mzda"`.
  Zvýšení téže částky se sečtou. Kde si varianty odporují, program ukáže obě místa a výsledek určíte sami.
  [Skládání variant](doc/scenare.md#skládání-variant)

### Průzkum celých variant

- `prozkoumej` umí kombinovat celé varianty a funguje i v běžném ročním scénáři. Za `kdyby` napíšete, co může nastat,
  za `volba`, z čeho vybíráte. [Jak průzkum zapsat](doc/scenare.md#průzkum-celých-variant)
- `spocitej --pruzkum` vypíše tabulku všech kombinací. Pod ní najdete, na které okolnosti volba závisí, o kolik nejvýš
  přijdete, když se rozhodnete předem, a kolik přidá každá změna sama i s ostatními.
  [Příklad](examples/scenare/pruzkum.md)
- `zprava --html` má pro průzkum přepínače. Zaškrtnete, co nastane, vyberete, co zvolíte, a hned vidíte výsledek i to,
  jestli jde o nejlepší volbu. [Zpráva o průzkumu](doc/nastroje.md#zpráva-o-průzkumu)
- Kombinaci, kterou nejde spočítat, tabulka označí i s důvodem a ostatní spočítá. Vybranou kombinaci vložíte do scénáře
  hotovou hlavičkou.
- Stejnou tabulku, závěry i přepínače má v propojeném plánu také průzkum, který zkouší jen hodnoty polí, třeba různé
  mzdy a výplaty. Dřív vypsal jen čísla nejlepších kombinací. V JSON k němu přibyla `matice`.
  [Příklad se dvěma firmami](doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk)

### Porovnání variant

- `porovnej` vypíše ze změněného seznamu jen změněná pole a řádky, které přibyly nebo zmizely. Dřív ukázal oba seznamy
  celé a rozdíl jste museli hledat. Doklady DPH uvádí pod jménem ze scénáře.
  [Jak porovnání číst](doc/scenare.md#sdílené-podklady-a-odvozené-varianty)
- Podklady v roční zprávě `zprava --html` uvádějí každý řádek seznamu zvlášť. Dřív byl celý seznam v jediné buňce
  a zdroje, potvrzení ani odhady jeho polí v ní nebyly.

### Věty u odhadu roku

- Obecná tvrzení, například že vyšší zisk nesníží pojistné, jsou nově dokázaná i pro odhad roku bez vyhlášených
  parametrů. Doklad u něj vynechá věty závislé na číslech vyhlášených let.
  [Co z vět vyplývá](doc/vystup.md#věty-k-použitým-pravidlům)

### Odhady v průzkumu

- Průzkum už mezi předpoklady neuvádí odhad mzdy po měsících, kterou nahradila pevná částka z jeho voleb.

### Stručný výsledek průzkumu

- `spocitej --json --souhrn` u průzkumu s cílem `nejnizsiVyplata` skončil chybou programu. Nově vrátí `rozhodnuti`
  i s důvody, proč ostatní možnosti nevyhověly. [Co souhrn obsahuje](doc/vystup.md#stručný-výsledek-pro-agenta)
- U kombinací hodnot polí v propojeném plánu bylo pole `rozdil` vždy prázdné. Nově uvádí rozdíl proti základu průzkumu.

### Nezaplacené nákupy kolem novely DPH z roku 2021

- Při zrušení registrace evidence `dph` vrací odpočet z nezaplacených nákupů až od 1. října 2021, kdy začal platit
  zákon. Dřív ho podle `splatnost` vrátila i u dřívějšího zrušení. Pole `dluhKeZruseni` jde nově zadat i pro rok 2021.
  [Oba výklady](doc/otazky.md#46-novela-dph-z-roku-2021-a-starší-nákupy-čl-ii-bod-1-zákona-č-3552021-sb)
- Po opravě dodavatele jde odpočet zase zvýšit do tří let. U nákupů do konce června 2021 lhůta nově běží ode dne opravy,
  dřív ji evidence počítala až od konce období.

## 25. prosince 2026

### Opravy výpočtu za rok 2020

- Solidární zvýšení daně sníží i uplatněná ztráta z minulých let. Dřív ji výpočet pominul a daň vyšla vyšší. Úřední
  pokyny počítají jinak než soud. [Oba výklady](doc/otazky.md#34-ztráta-z-minulých-let-a-solidární-zvýšení-v-roce-2020--16a)
- Zdravotní pojistné OSVČ už nezvyšují neuhrazené pohledávky ani zásoby zadané v `osvc.prechod`, dluhy ho
  nesnižují. [Co do základu patří](doc/hranice-modelu.md#zdravotní-pojistné-osvč)

### Slevy při zápočtu zahraniční daně

- Řádek `uplatnene slevy § 35ba` už neobsahuje započtenou zahraniční daň. Daň ani bonus se tím nemění.

### Přehled pro zdravotní pojišťovnu

- Nový příkaz `prehled` vypíše řádky přehledu OSVČ za roky 2020 až 2026 včetně přeplatku nebo doplatku a nové zálohy.
  [Jak přehled sestavit](doc/vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu)

### Zrušený název `cz-tax`

- Odkaz `./cz-tax` jsme zrušili, ve skriptech ho nahraďte `./berne`. České i anglické příkazy zůstávají a starší
  snímky přečtete dál. Kdo má uložený skript doplňování, vytvoří si ho podle
  [návodu](doc/rychly-start.md#doplňování-příkazů) znovu.

### Důkaz výpočtu

- Nový příkaz `dukaz` nechá roční výsledky variant potvrdit jádrem Leanu. Umí daň z příjmů včetně zápočtu, paušální
  režim a roční pojistné OSVČ. S `--vystup` uloží soubor, který lze ověřit znovu.
  [Co důkaz potvrzuje](doc/vystup.md#důkaz-výpočtu)

### Hranice daňového bonusu

- U variant s dětmi přibyla hranice `minimalniBonus`. Rezervy i průběh příjmu ukážou, kdy bonus klesne pod 100 Kč
  a zanikne. [Všechny poklesy čistého příjmu s jedním dítětem](doc/vysledky.md#věty-o-změně-příjmu)

### Kontrola dat

- Program odmítne datum před rokem 1900. Překlep v roce nabytí, například 0207 místo 2007, dřív prošel a příjem
  z prodeje vyšel jako osvobozený.

### Odpisy firmy

- Program odmítne technické zhodnocení, které neodpisovanou věc posune nad 80 000 Kč. Dřív pro ni do dalšího roku
  převedl příliš vysokou cenu. [Omezení odpisů](doc/hranice-modelu.md#daň-z-příjmů-právnických-osob)

### DPH

- Opravu prodeje v OSS přijme evidence i u plátce celé tři roky od lhůty pro původní přiznání. Dřív ji odmítla už po
  lhůtě pro opravu české daně. [Přiznání OSS](doc/dph.md#přiznání-oss)

## 24. prosince 2026

### Daň z nemovitých věcí

- Nový příkaz `nemovitosti` spočítá daň z bytu, domu, garáže nebo pozemku na roky 2025 až 2027. Umí podíly, místní
  koeficienty, podnikání v domě i osvobození a ukáže řádky přiznání. [Jak nemovitosti zapsat](doc/nemovitosti.md)
- Za každý kraj řekne, zda podat přiznání nebo jen oznámení, do kdy a kdy zaplatit splátky. Stačí označit koupené,
  změněné a prodané nemovitosti. [Přiznání a platby](doc/nemovitosti.md#přiznání-a-platby)

### DPH u zboží z EU, dovozu a vývozu

- Evidence `dph` přijme zboží koupené v EU i mimo ni a zboží prodané do zahraničí. Určí den přiznání, řádky 3, 4, 7, 8,
  20 a 22, souhrnné i kontrolní hlášení. [Jak zboží zapsat](doc/dph.md#zboží-přes-hranice)
- U neplátce sleduje roční limit 326 000 Kč pro zboží z EU a řekne, kdy se stane identifikovanou osobou.
- Nákup má nová pole `odkud`, `celniHodnota`, `clo`, `vedlejsi` a `spotrebniDan`, prodej `kam`, `prepravaDolozena`
  a `vyvezeno`, evidence `porizeniZboziOd`.
- U prodeje zboží se zadaným `odberatel` je nově povinné `kam`. Zboží předané v Česku má `kam = tuzemsko`.

### Prodej spotřebitelům do EU a režim OSS

- Evidence `dph` hlídá limit 10 000 EUR pro zboží na dálku a digitální služby. Prodej, který ho překročí, i všechny
  další zdaní sazbou státu zákazníka. [Jak prodej zapsat](doc/dph.md#prodej-spotřebitelům-do-eu)
- Sestaví přiznání OSS v eurech za každé čtvrtletí, po státech a sazbách, včetně oprav za vrácené zboží. Podle dne
  přihlášky určí, od kdy OSS platí a co musíte přiznat přímo v cizím státě.
- Evidence má nová pole `zdaneniVEuOd`, `ossOd`, `ossPrihlaska`, `kurzyOss` a `vyporadaniOss`, prodej `stat`
  a `zahranicniSazba`.
- Pro služby spotřebitelům přibyly v `plneni` hodnoty `zprostredkovani`, `prepravaZbozi`, `praceNaMoviteVeci`,
  `poradenstvi` a `digitalniSluzba`. [Místo plnění](doc/dph.md#místo-plnění)
- Změna výsledku: služba spotřebiteli s místem plnění v jiném státě EU, například oprava domu v Rakousku, je nově na
  řádku 24 místo 26. Daň se nemění.

### Vrácení DPH z prodeje, který vám nezaplatili

- Evidence `dph` sníží odvedenou daň, když odběratel nezaplatí a máte zákonný důvod, třeba konkurs, exekuci nebo dvě
  výzvy. Pozdější úhrada nebo pojistné ji zase zvýší. Přiznání doplní o řádek 33 a kontrolní hlášení o příznak P.
  [Jak opravu zapsat](doc/dph.md#nezaplacený-prodej)
- Prodej má nová nepovinná pole `splatnost`, `nedobytnost`, `nahrady`, `rizeni`, `dluznik` a `puvodneCtvrtletne`. Se
  splatností výpis ukáže, odkdy lze malou nezaplacenou fakturu opravit.

### Vrácení odpočtu DPH z nezaplacené faktury

- Evidence `dph` po uplynutí lhůty sníží odpočet z nákupu, který jste nezaplatili, a po úhradě ho zase zvýší. Přiznání
  doplní o řádek 34 a kontrolní hlášení o příznak P. [Jak splatnost zapsat](doc/dph.md#nezaplacený-nákup)
- Nákup má nová nepovinná pole `splatnost` a `splatky`. Úhrady po částech v `platby` jdou nově zadat i u tuzemské
  faktury.
- Bez údaje o úhradě a splatnosti se výsledek nemění, výpis ale nákup připomene.
- Odpočet se sníží i tehdy, když si nezaplacenou daň opraví dodavatel, třeba po schváleném oddlužení. Opravy se
  zapisují do nového pole nákupu `nedobytnost`. [Jak opravu zapsat](doc/dph.md#když-dodavatel-opraví-svou-daň)
- Při zrušení registrace se nově počítá i loňská oprava poměrného odpočtu.

### Úprava odpočtu DPH při změně použití a prodeji majetku

- Evidence `dph` upraví odpočet z dlouhodobého majetku v dalších letech, když se změní jeho použití, když ho prodáte
  nebo když ztrátu nedoložíte. Totéž platí pro velkou opravu prodané nemovité věci. Přiznání doplní o řádek 60.
  [Jak změnu zapsat](doc/dph.md#změny-u-majetku)
- Nákup má nová nepovinná pole `vyuziti`, `vyrazeno`, `duvodVyrazeni` a `hodnotaOpravy`. `uvedenoDoUzivani`
  a `nemovitost` jdou zadat u každého majetku.
- U majetku s kráceným odpočtem z minulých let se nově projeví i změna vypořádacího koeficientu o víc než 10 procentních
  bodů. Pokud jste ho krátili dřív než loni, zadejte proto `rokPouziti` a `koeficientUplatneni`.

### Zrušení registrace k DPH

- Evidence `dph` spočítá poslední přiznání a daň, kterou plátce při zrušení registrace vrátí ze zásob, z majetku a z
  nezaplacených faktur. Prodeje po konci registrace už daň nemají. [Jak zrušení zapsat](doc/dph.md#zrušení-registrace)
- Přibyla nepovinná pole `platceDo` a `zruseniBezSnizeni`, u nákupu `zbyvaKeZruseni`, `vUzivani` a `dluhKeZruseni`.

### Vyrovnání odpočtu DPH u zboží

- Evidence `dph` vrátí nebo doplní odpočet ze zboží, zásob a drobného majetku, které nakonec posloužily jinému účelu
  nebo se ztratily. Část nákupu určí nové pole `zaklad` ve `vyuziti`. [Jak vyrovnání zapsat](doc/dph.md#zboží-použité-jinak)

### Limit odpočtu DPH u osobního automobilu

- Evidence `dph` omezí odpočet u automobilu a jeho technického zhodnocení na 420 000 Kč podle dne nákupu a dne, kdy
  začal sloužit. Nákup má nová nepovinná pole `vybranyAutomobil` a `drivejsiDanAutomobilu`. [Jak automobil zapsat](doc/dph.md#automobil-s-limitem-odpočtu)

### Odpočet DPH z nákupů před registrací

- Evidence `dph` spočítá novému plátci odpočet ze zásob a dlouhodobého majetku, které měl ke dni registrace, a zařadí ho
  na řádek 45 prvního přiznání. [Jak nákup zapsat](doc/dph.md#nákupy-před-registrací)
- Nákup má nová nepovinná pole `zbyvaKRegistraci`, `uvedenoDoUzivani` a `nemovitost`. Dosavadní evidence počítají totéž.

### Krácený a poměrný odpočet DPH

- Evidence `dph` počítá částečný odpočet u nákupů společných pro zdaněná a osvobozená plnění (`ucel = kraceny`)
  i u soukromého užití (`pomer`), také u služeb ze zahraničí a v přenesení. V posledním období roku odpočet vypořádá
  podle skutečnosti. Přiznání doplní o řádky 45 a 50 až 53. [Jak nákup zapsat](doc/dph.md#krácený-a-poměrný-odpočet)
- Nákup má nová nepovinná pole `pomer`, `skutecnyPomer`, `rokPouziti` a `koeficientUplatneni`, evidence
  `zalohovyKoeficient`, který je povinný u kráceného odpočtu.
- Osvobozené prodeje plátce se nově objeví v přiznání na řádku 26 nebo 50. Od roku 2025 přibudou na řádcích 50 a 51 i
  prodeje z téhož roku před registrací, do koeficientu se nepočítají. U zálohy na plnění osvobozené bez nároku proto
  doplňte `urcite`. Daň se tím nemění.
- Plátce může zapsat osvobozenou službu do zahraničí, nárok na odpočet uvede v `rezim`.

### Přenesení daňové povinnosti

- Evidence `dph` přijme stavební práce, odpad, vybrané zboží a další plnění, u kterých přiznává daň odběratel. Režim
  určí z druhu plnění, plátcovství obou stran, použití a hranice 100 000 Kč a důvod vypíše u dokladu. Přiznání doplní
  o řádky 10, 11 a 25 a kontrolní hlášení o části A.1 a B.1.
  [Jak doklad zapsat](doc/dph.md#přenesení-daňové-povinnosti)
- Prodej a nákup mají nová nepovinná pole `preneseni`, `odberatelPlatce` nebo `dodavatelPlatce`, `ekonomickaCinnost`,
  `nucenyProdej`, `dohodaPreneseni` a `zdanenyZaklad`, platba `ocekavanoPreneseni`. Dosavadní evidence počítají totéž.

### Kontrolní hlášení k DPH

- Příkaz `dph` sestaví z evidence kontrolní hlášení: období a lhůtu podle právní formy, zařazení dokladů do částí
  A.2, A.4, A.5, B.2 a B.3, vazbu na řádky přiznání a pole, která je třeba doplnit. Chybu zjištěnou po lhůtě
  a později doručený opravný doklad promítne do následného hlášení. Přiznání se nemění.
  [Jak hlášení sestavit](doc/dph.md#kontrolní-hlášení)
- Prodej, nákup, platba a oprava přijmou `cisloDokladu`, tuzemský prodej a nákup také `dic`, prodej `bezDic`
  a evidence `pravnickaOsoba`. Všechna pole jsou nepovinná.

### Riziková práce a příspěvek na spoření

- Rozpis `prace` přijme v `narocnaPrace` práci záchranáře, podnikového hasiče a práci ve čtvrté kategorii. Základ
  rozdělí podle odpracovaných hodin a použije vyšší sazbu zaměstnavatele platnou v daném roce.
- Z `rizikoveSmeny` a `prispevekNaSporeni` spočítá povinný příspěvek zaměstnavatele na penzijní spoření, jeho splatnost
  a dopad na daň po překročení 50 000 Kč. Propojený plán ho zahrne do nákladu firmy a do `mzdoveOdvody`, řada let
  přenese prosincovou platbu. Dosavadní scénáře počítají totéž. [Riziková práce](doc/vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření)
- Příkaz `terminy` vrací v `mzdoveOdvody.sporeni` splatnost příspěvku za každý měsíc.

### Úrazové pojištění zaměstnanců

- Firma v propojeném plánu může zadat `urazovePojisteni` s kódem převažující činnosti nebo přímo sazbou. Výstup rozepíše
  čtvrtletní pojistné se splatností a zahrne ho do nákladu i daně firmy. Čistá mzda se nemění, dosavadní scénáře
  počítají totéž. [Jak pojištění zadat](doc/propojene-scenare.md#úrazové-pojištění-zaměstnanců)
- Příkaz `terminy` vrací v `urazovePojisteni` splatnost za každé čtvrtletí.

## 23. prosince 2026

### Měsíční odvody zaměstnavatele

- Firma v propojeném plánu s `rozpisOdvodu = ano` ukáže každou měsíční platbu za všechny zaměstnance: sociální pojistné
  z úhrnu, zdravotní pojistné po pojišťovnách, zálohy na daň po bonusech a srážkovou daň. U každé uvádí splatnost
  a porovná ji s `uhrazeneOdvody`. Pojišťovnu osoby určuje `pojistovna`, děti v měsíční záloze `detiUPlatce`.
  Dosavadní scénáře počítají totéž. [Odvody firmy](doc/propojene-scenare.md#měsíční-odvody-firmy)
- Příkaz `terminy` vrací v `mzdoveOdvody` splatnost odvodů za každý měsíc.

### Slevy na sociálním pojistném

- Rozpis `prace` přijme v `slevyPojistneho` slevu zaměstnavatele za vybrané zaměstnance na kratší úvazek, slevu
  pracujícího starobního důchodce a slevu u sezónní dohody v ovocnářství a zelinářství. Každý měsíc ověří úvazek,
  hodiny, výdělky, lhůty i souběh a u zamítnuté slevy vypíše důvod. Propojený plán je přijímá u osoby. Dosavadní scénáře
  počítají totéž. [Slevy na pojistném](doc/vstup/prijmy.md#slevy-na-sociálním-pojistném)

### Roční zúčtování zaměstnance

- Nový objekt `rocniZuctovani` určí, zda poslední zaměstnavatel daň zúčtuje, a spočítá vratku i doplatek bonusu. Ukáže
  překážky, hranici 50 Kč i to, co zbude bez žádosti nebo při pozdějším přiznání. Dosavadní scénáře počítají totéž.
  [Zúčtování](doc/vstup/platby.md#roční-zúčtování-zaměstnavatelem)
- Rozpis mezd uvádí v `prace.zamestnavatele` roční čistou mzdu, odvody a náklad každého zaměstnavatele. [Platební
  kalendář](doc/nastroje.md#platební-kalendář) přidává lhůtu pro žádost.

### Tečka a čárka v částkách

- Zápis `600.000 Kč` dříve bez upozornění znamenal 600 Kč. Nově ho překladač odmítne v Markdownu i v CSV, stejně jako
  seznam `45,500 Kč`, který se četl jako dvě částky. Tisíce oddělte mezerou. Kurzy s třemi desetinnými místy platí dál.
  [Zápis částek](doc/scenare.md#ruční-zápis)

### Koruny u částky v cizí měně

- Zápis `castka = 25 000 Kč` u platby s `mena = EUR` dříve prošel a výpočet částku ještě vynásobil kurzem. Nově ho
  překladač odmítne, v Markdownu i v CSV. Totéž platí pro doklady DPH, zůstatky a zahraniční platby v propojeném plánu.
  Zkontrolujte starší scénáře, ve kterých jste jednotku u cizí měny uvedli. [Zápis částek](doc/scenare.md#ruční-zápis)

### Řada let a domácnost

- Prodej podílu, splacený cenný papír a přijatý dar se v [řadě let](doc/vstup/roky.md) zdanily znovu v každém dalším
  roce. Nově platí jen ve svém roce, stejně jako skutečný `tok`. Starší řady s těmito údaji přepočítejte.
- Zdravotní záloha z přehledu za rok s kratší činností vychází ze skutečného počtu měsíců, ne vždy z dvanácti.
- [Rozdělení v domácnosti](doc/plany.md#rozdělení-v-domácnosti) u nulového podílu nepřičte pojistné OSVČ manželovi,
  který sám nepodniká. Spolupráce proto dříve vycházela výhodněji, než byla. Výstup nově vyjmenuje chybějící pojistné.
- Odstup u [paušálního režimu](doc/vstup/pausalni-rezim.md#paušální-režim-na-další-rok) se hledá až do změny o 2 000 000 Kč, dříve
  hledání skončilo zhruba v polovině.

### Firmy a propojené plány

- Technické zhodnocení dokončené v prvním roce odpisování se nově odpisuje jako součást vstupní ceny. Dříve výpočet
  použil sazbu pro zvýšenou cenu, u stroje za 1 000 000 Kč se zhodnocením 200 000 Kč tak vyšel odpis 240 000 Kč místo
  132 000 Kč. [Majetek firmy](doc/dppo.md#majetek)
- Firma založená během roku zadá celý rok a v `mesicuPrijmu` počet měsíců od vzniku. Zálohy na další rok pak vyjdou z
  daně přepočtené na dvanáct měsíců. Dříve pole u celého roku skončilo chybou, v propojeném plánu chybělo. [Vstup](doc/dppo.md#vstup-a-výsledek)
- Výsledek po dani u firmy s přijatým podílem odečítá i srážku z tohoto podílu.
- Zahraniční srážka z platby od `zahranicniSubjekt` už nezvyšuje české odvody osoby, stejně jako u zkratky
  `zahranicniDividenda`. Čistý tok zůstává stejný.
- Neosvobozená platba [zahraniční matce](doc/fond-a-holding.md#zahraniční-převody) bez srážky nebo s nižší srážkou, než určuje zákon a smlouva, zůstane k ověření.
  Dříve prošla jako doložená.
- Samostatný nástroj `tools/owner.py` pro společníka více firem jsme odebrali. Stejné částky i interaktivní zprávu
  dává [průzkum výplat](doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk). Vlastní plán v JSON přepište podle
  [šablony](examples/sablony/spolecnik.md) a [příkladu](examples/scenare/spolecnik.md). `vysledekPredMzdou`, `starsiZisk`
  a `podilNaZisku` se jmenují stejně, nabídky `mzdyPoPololeti` a `vyplaty` patří do průzkumu jako `firma.mzda.osoba`
  a `firma.vyplataZisku`.

### DPH

- Kdo má osvobozený nájem nad limitem obratu a k němu službu do ciziny nebo mimořádný prodej zdanitelného majetku, stane
  se [plátcem](doc/dph.md#roční-evidence-a-registrace). Dříve ho výpočet posoudil, jako by měl jen osvobozená plnění.
- Platba za [službu delší než rok](doc/dph.md#cizí-měna-více-plateb-a-dlouhé-služby) nejdřív uhradí část přiznanou ke konci roku a daň vznikne jen ze zbytku. Dříve z ní
  výpočet počítal novou daň předčasně nebo doklad odmítl.
- U podnikatele z EU bez DIČ rozhoduje o vzniku identifikované osoby den služby nebo dřívější platby, ne vystavení
  dokladu. Služba zdarma nikoho identifikovanou osobou neučiní.
- Platbu ve `vyporadani` s dnem, ke kterému žádné [přiznání](doc/dph.md#odpočty-a-přiznání) nepatří, výpočet odmítne. Dříve ji započetl jen do
  peněžního toku.
- Prodej zboží s polem `odberatel` nebo `plneni` už neprojde jako běžný tuzemský prodej. Hláška poradí, jak zapsat zboží
  předané v Česku.

### Výpis od brokera

- Výklady `podlePlneniSPropadlouPremii` a `spolecneSPropadlouPremii` uplatní prémii propadlé opce [v roce expirace](doc/kontrakty.md#přelom-let),
  dříve v roce nákupu. Kdo počítal roky samostatně, o výdaj přišel. Obchody v jediném roce se nemění.
- [Porovnání výkladů](doc/kontrakty.md#přelom-let) v řadě let nabídne i výklad, který se projeví jen v některém roce. Dříve ho vynechalo, i když pro
  celou řadu vycházel nejnižší. Uloženou volbu lze zapsat i do roku, ve kterém nic nemění.

### Rozsah odpovědi

- Když mzda spolu s podnikáním přesáhne roční maximum důchodového pojištění a zadání úhrn základů ze zaměstnání nezná,
  `over` i `spocitej` na to upozorní. Dříve bez upozornění vyšlo pojistné, jako by zaměstnání nebylo.
- `over --striktni` u [průzkumu](doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk) kontroluje veličinu jeho cíle. Průzkum nejvyššího čistého
  příjmu bez pojistného OSVČ tak už neprojde jen proto, že je známá daň.
- [Rezervy do hranic](doc/nastroje.md#rezervy-do-zákonných-hranic) měří obrat pro DPH u spolupracujících manželů před
  rozdělením příjmů. Dříve viděly jen část podnikatele a upozornění na registraci mohlo chybět. U daně ze samostatného
  základu ukážou i úhrn příjmů, do kterého se daň nepředepíše.

### Srozumitelnější hlášky

- Když by firma skončila ve ztrátě, [srovnání OSVČ a s.r.o.](doc/plany.md#osvč-nebo-sro) napíše, proč výplata z firmy
  v tabulce chybí.
- Chyby výplat, měsíčních mezd a polí v procentech jmenují pole, které je třeba opravit. Příkaz `sro` při nízkém zisku
  poradí, jak spočítat samotný podíl.
- Odmítnutá [oprava dokladu DPH](doc/dph.md#opravy) řekne, proč ji evidence neumí a co zapsat místo ní. Kurz jiného dne lze potvrdit i u
  měny, pro kterou ČNB vyhlašuje jen měsíční kurz.
- Tabulka výpočtu uvádí u důchodového pojištění znění obou zákonů, dříve v letech 2020–2023 a 2027 jen jednoho.
- Chyba zápočtu zahraniční daně nebo přechodu na paušální režim už neukazuje na pole `pojistne`. U spolupráce manželů má
  chyba číslo varianty ze zadání.
- Příkaz `roky` nad evidencí DPH rovnou odkáže na `dph`. U platby v CSV bez dokladu výpis řekne, které sloupce vyplnit.
- [Kontrola kontraktů](doc/kontrakty.md) i roční výpočet ukáže u vynechané pozice buňku, kterou je třeba opravit, a pole pod názvem ze
  scénáře. Neznámý výklad doplní seznamem platných názvů. Poplatek s překlepem v ID události už nehlásí chybějící
  kontrakt.
- Blok se značkou `Berne`, `{berne}` nebo odsazený o čtyři mezery překladač dříve tiše vynechal. Nově na něj upozorní.
  [Zápis bloku](doc/scenare.md#jak-se-zapisují-vstupy)
- Chyba při porovnání dvou snímků ukáže soubor, ve kterém je. Chyba cílové cesty se už nepřisuzuje scénáři a chybějící
  sestavení ohlásí všechny příkazy stejně. V JSON mají druh `soubor` a `sestaveni`.
- `snimek porovnej` hlásí změnu rozsahu odpovědi jen při jiném účelu, úplnosti nebo upozornění, ne kvůli jiné částce.
- `vyklady`, `kontrakty` a `epo navod` nad evidencí DPH odkážou na příkaz `dph`.
  [Samostatné nástroje](doc/nastroje.md) u řady let, propojeného plánu a neznámého pole poradí, co použít.
- Doplňování příkazů funguje i ve starším Bashi z macOS, [návod](doc/rychly-start.md#doplňování-příkazů) používá `eval`.

## 22. prosince 2026

### Služby pro zahraniční zákazníky v DPH

- [Služba pro firmu z EU](doc/dph.md#služby-do-zahraničí) nevstoupí do obratu ani do české daně. Plátci ji výpočet uvede
  na řádku 21 nebo 26, u zákazníka s DIČ připraví údaje pro souhrnné hlášení. Neplátci ukáže den, od kterého je
  identifikovanou osobou. [Tři služby pro rakouskou firmu](examples/scenare/dph-konzultace-eu.md)
- U prodeje doplňte `odberatel`, `plneni` a případně `dic`. Dosavadní prodeje zůstávají tuzemské.
- U prodeje i nákupu lze zadat [zvláštní místo plnění](doc/dph.md#místo-plnění), například u nemovitosti, vstupenky nebo
  krátkodobého nájmu auta, a osvobozenou službu.
- Doklad může být [v cizí měně](doc/dph.md#cizí-měna-více-plateb-a-dlouhé-služby) s doloženým kurzem. Nákup ze zahraničí
  přijme více plateb předem a službu delší než dvanáct měsíců. V CSV přiřadíte platbu nákupu sloupcem `nakup`.
- [Slevu, zvýšení ceny i storno](doc/dph.md#opravy-služeb-přes-hranice) lze zapsat i u služby ze zahraničí a do zahraničí.
- Kdo čte JSON, najde den a období daně u nákupu v seznamu `udalosti`, protože jich může být víc.

### Služby ze zahraničí v DPH

- [Evidence DPH](doc/dph.md#služby-ze-zahraničí) spočítá daň ze softwaru, reklamy a dalších služeb koupených od firem
  z jiného státu. Neplátci určí den, kdy se stal identifikovanou osobou, lhůtu přihlášky a přiznání jen za měsíce
  s daní. Plátci daň přizná a podle zadaného uplatnění odečte. [Stejný software v obou rolích](examples/scenare/dph-software.md)
- U nákupu doplňte `dodavatel` a `plneni`, při platbě předem i `urcite`. Dosavadní evidence platí beze změny.
  Nákup s nulovou daní bez dodavatele model dál počítá jako tuzemský, nově na to ale upozorní v `over` i `dph`.
  Dříve takto mohla bez upozornění projít i zahraniční faktura, ze které má daň odvést zákazník.

### Oprava nákupu bez daně

- Sleva nebo zvýšení ceny u nákupu s nulovou daní změní výdaj i náklad jen o zadaný základ. Dříve výpočet
  přidal i daň, která na dokladu nebyla. [Opravy v evidenci DPH](doc/dph.md#opravy)

### Opravy roční daně a odhadu

- Dodatečné prohlášení k dani podle § 38k odst. 7 potvrdíte [polem `prohlaseniUVsech`](doc/vstup/platby.md#přiznání-platby-a-peněžní-tok)
  i u měsíčních mezd a rozpisu vztahů. Povinnost podat přiznání jen kvůli dřívějším měsícům pak nevznikne.
- Zhodnocení elektromobilu převezme s [polem `cenaVozidla`](doc/dppo.md#majetek) poměr vozidla. Dříve čerpalo vlastní
  limit 2 000 000 Kč.
- V [odhadu dalšího roku](doc/vstup/roky.md#rok-bez-vyhlášených-parametrů) roste se mzdou i rozhodná částka vedlejší
  činnosti.

### České názvy ve scénářích

- V Markdownu a JSON můžete psát `investicniVypis`, u propojené osoby také `tokZVypisu`.
  Pro opce a futures použijte i v CSV `kupniOpce`, `prodejniOpce` a `futures`. Pro výběr výkladu
  stačí například `volbaVykladu.kontrakty = podlePlneni`. [Slovník](doc/gramatika/v1.md#názvy-polí-a-voleb)
  uvádí všechny dvojice názvů. Dosavadní zápis zůstává platný ve verzi 1.
- `./berne preloz examples/scenare/hotovost.md --ceske-nazvy` vydá JSON s českými názvy.
  Bez této volby zůstane překlad stejný pro skripty čtoucí například `varianty[0].broker.kontrakty`.
  V dokladu najdete stejná ID výkladů i cesty k podkladům.
- V [samostatném hledání mzdy](doc/plany.md#hledání-mzdy) můžete zadat `"krokMzdy":"automaticky"`.
  Pro nástroje čtoucí EBNF je k dispozici [převod názvů pravidel](doc/gramatika/v1.md#převod-názvů-pravidel-ebnf).

## 21. prosince 2026

### Výpočty a přiznání za starší roky

- [Roční výpočet](README.md#co-se-liší-podle-roku) pokrývá roky 2020 až 2027. Pro rok 2020 zkontrolujte
  [podklady ke mzdě, úrokům a pojistnému OSVČ](doc/podklady.md#podklady-pro-rok-2020).
- V terminálu ukáže `roky` [přenosy ztrát a záloh](doc/scenare.md#výstup-v-terminálu) podle roku původu
  a použití. Přepínač `--detail` doplní zdroje částek. [Dílna přes osm let](examples/scenare/roky-historie.md)
- V [propojené řadě let](doc/scenare.md#propojená-řada-let) porovnáte roky vedle sebe za každou osobu
  i firmu. Samostatná tabulka ukáže přenosy, které čekají na potvrzení.
- Příkazy EPO podporují přiznání za roky 2020 až 2026. [Kódy formulářů podle roku](doc/prikazy.md#formuláře-epo-podle-roku)
  najdete i v `./berne epo --help`.

### První spuštění a příkazy

- Samotné `./berne` nově vypíše [první kroky](doc/rychly-start.md) a skončí úspěšně. Úplná nápověda
  zůstává pod `./berne --help`. Nabídka `./berne zaloz --seznam` v terminálu zkrátí souvislé roky na rozsah.
- Při překlepu ve volbě nástroj navrhne opravu podle zadaného příkazu. V terminálu přidá příkaz pro zobrazení nápovědy.
- Nástroj spustíte přes `./berne`. [České i anglické příkazy a volby](doc/prikazy.md)
  zůstávají rovnocenné. Dosavadní `./cz-tax` funguje dál. Doplňování v shellu obnovíte podle
  [návodu](doc/rychly-start.md#doplňování-příkazů).
- Pro přísnou kontrolu nahraďte ve skriptech `--prisne` volbou `--striktni`. Původní český název vyvolá chybu
  s nápovědou. Anglické `--strict` zůstává v platnosti.
- Bloky [scénáře v Markdownu](doc/scenare.md#jak-se-zapisují-vstupy) označujte `berne`.
  Příkaz `./berne zaloz` už tuto značku používá. Starší soubory fungují bez úprav.
- Výpočetní program se nově jmenuje `berne-model`. Po aktualizaci ho znovu sestavte. Ve skriptech,
  které spouštějí přímo `dpfo`, změňte cestu na `model/.lake/build/bin/berne-model`.
- `diagnostika` rozpozná změny programu a vstupů sestavení. Pokud u staršího sestavení chybí záznam,
  spusťte jednou `./berne sestav`. Při vývoji lze [přenést vlastní sestavení](doc/vyvoj.md#místní-přenos-sestavení-při-vývoji)
  na kompatibilní stroj.

## 20. prosince 2026

### Výsledky a soukromé zprávy

- Příkaz `diff` v terminálu zkracuje propojené plány na srovnání po subjektech.
  Pro podrobný výpis přidejte `--detail`. Při přesměrování zůstává podrobný výstup.
- Roční výsledek odlišuje daň a pojistné za rok od doplatku po zálohách. Uvádí změnu vstupů,
  vliv korekcí a podmínky, za nichž lze varianty srovnat.
- [Galerie](doc/galerie.md) ukazuje nové ovládání zpráv. V roční zprávě porovnáte dvě varianty podle
  vlastní volby a vytisknete jejich rozklad pro konzultaci. Příkaz `report --out` hlídá přepsání souboru.
- Příkaz `pending` sdružuje zděděné otázky v terminálu. Po jejich doplnění ověřte
  [úplnost pro svůj účel](doc/scenare.md#stačí-údaje-pro-moji-otázku) příkazem `check --ucel … --strict`.

### Návrat k plánu

- `pending --predani` ukáže poslední výslovně potvrzené údaje v každém oddílu.
  `run --json --souhrn` vrátí [částky a kontrolu](doc/vystup.md#stručný-výsledek-pro-agenta) bez úplného dokladu.
  Původní `run --json` zůstává k dispozici.
- U přeshraniční platby se chybějící smluvní pole zobrazí i při přísné kontrole.
  Katalog hypoték upřesňuje význam data `obstaranoDne`.

### Při přechodu ze starší verze

- Lake se přesunul do adresáře [model](model/README.md). Po aktualizaci spusťte z kořene
  `./cz-tax build` a `./cz-tax doctor`. Skripty spouštějící přímo binárku upravte na
  `model/.lake/build/bin/dpfo`.
- U [průběžného výpisu brokera](doc/kontrakty.md) zadejte `broker.vypisDo`.
  Bez data předpokládá výpočet celý rok. U průběžného výpisu čtěte dílčí tok, roční součet zůstane neurčený.
- Před aktualizací uschovejte [snímek výpočtu](doc/podklady.md#snímek-výpočtu).
  Po aktualizaci lze původní zadání přepočítat a zjistit, co se změnilo.
