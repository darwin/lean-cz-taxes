# Studijní materiály z daňového modelu

[Náměty a rešerše](README.md) · 20. 12. 2026

## Motivace

Student si ve sbírce přečte, že příjem z prodeje akcií je v daném příkladu osvobozený.
Dokázal by poradit i klientovi, který prodal o korunu dráž nebo o den dřív?
Kdy mu k rozhodnutí stačí roční úhrn prodejů a kdy si musí vyžádat datum nabytí akcií?

Řešený příklad ukazuje jeden postup. Student potřebuje vidět i ostatní možnosti, pochopit,
který údaj mezi nimi rozhoduje, a sledovat dopad až do přiznání. Když si sám změní zadání,
chybí mu k nové variantě řešení, podle kterého by si ověřil vlastní úvahu. I správný výsledek
může získat z chybného důvodu.

Lektor může připravit několik variant ručně. Po každé novele pak musí dohledat, které části výkladu,
zadání a řešení potřebují úpravu. Kdyby se například zvýšil limit osvobození, obě původní prodejní ceny
by se mohly ocitnout pod ním. Cvičení by přestalo ukazovat rozdíl mezi dosažením a překročením limitu.

**Cílem je, aby student u neznámého případu sám poznal, na co se zeptat, které ustanovení použít
a jak svůj závěr vysvětlit.** Lektor by měl mít možnost připravit k témuž pravidlu další zadání
a ověřit, že i po změně zákona procvičuje zamýšlenou dovednost.

## Návrh

**Ze stejného modelu bychom mohli generovat učebnici, procvičovací příklady i jejich ověřená řešení.**
Student by si v mapě daní vybral otázku, prošel si rozhodovací strom a z kterékoli jeho větve
si nechal připravit nové zadání. Z chybného kroku v řešení by se mohl vrátit přímo k vysvětlení
a k příslušnému ustanovení. Po novele by se daly všechny tři materiály znovu sestavit a porovnat.

Autor lekce by každou otázku propojil s pravidlem v Leanu. Například hranici osvobození by pak
učebnice převzala z téhož pravidla, podle kterého generátor vybírá zadání a výpočet určuje řešení.
Autor by doplnil vysvětlení, typické omyly a návaznosti na ostatní témata.

[Ukázka lekce](#jedna-lekce-ve-třech-podobách) · [Učebnice](#učebnice-jako-mapa-souvislostí) ·
[Procvičování](#jak-generovat-úlohy) · [Řešení](#jak-ověřit-a-vysvětlit-řešení) ·
[Novely](#co-se-změní-po-novele) · [Zkoušky KDP](#příprava-na-zkoušky-daňového-poradce) ·
[Pokus s DPH](#co-jsme-vyzkoušeli-na-registraci-k-dph)

## Jedna lekce ve třech podobách

Vezměme [prodej cenných papírů při zaměstnání](../../examples/scenare/domacnost.md).
Zaměstnanec má za rok 2026 hrubou mzdu 600 000 Kč, uplatňuje obě děti po celý rok a odečítá
48 000 Kč na úrocích z hypotéky. Uvažuje o jediném letošním prodeji soukromých cenných papírů.
Pořídil je za 50 000 Kč a nesplňuje časový test. Jak by tyto údaje využila lekce?

1. **Učebnice.** Na grafu si posouvá prodejní cenu. Vidí, kde se mění osvobození, a může sledovat
   dopad přes dílčí základ podle § 10 až do roční daně. V mapě zjistí, proč se při posuzování
   [hodnotového testu](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/ostatni)
   porovnává s limitem úhrn příjmů z prodejů ještě před odečtením výdajů.
2. **Cvičná úloha.** „Klient může prodat za 100 000 Kč nebo za 100 001 Kč. Kolik z prodeje vstoupí
   do dílčího základu podle § 10? O kolik se bude lišit roční daň? Co ještě potřebujete k určení doplatku?“
   Tentokrát student nevidí graf ani nápovědu.
3. **Vzorové řešení.** U první ceny je celý příjem osvobozený podle
   [§ 4 odst. 1 písm. t)](../../sources/esbirka/sb-1992-586/2026-08-01.md#-4). U druhé po odečtení
   pořizovací ceny vstoupí do [§ 10](../../sources/esbirka/sb-1992-586/2026-08-01.md#-10) částka 50 001 Kč.
   Základ po odpočtu úroků a zaokrouhlení stoupne z 552 000 na 602 000 Kč. Při stejné slevě a zvýhodnění
   na děti tak [roční daň](../pribehy.md#2-zaměstnání-děti-hypotéka-a-prodej-cenných-papírů)
   vzroste o 7 500 Kč. K určení doplatku chybí výše sražených záloh.

Student, který v obou případech osvobodí příjem, protože vydělal nejvýše 50 001 Kč, zaměnil příjem za zisk.
Další zadání by mu mohlo ponechat stejnou prodejní cenu a změnit jen pořizovací náklady.
Dokáže před výpočtem říct, který krok se tím změní a který zůstane stejný?

## Učebnice jako mapa souvislostí

Na úvodní mapě by student viděl, jak na sebe kapitoly navazují a která témata model dosud nepokrývá.
Do stejné kapitoly by mohl vstoupit podle daně, životní situace nebo paragrafu.
U podnikatele by například sledoval, jak se rozhodnutí o výdajích projeví v dani z příjmů,
pojistném a zálohách. K otázce registrace k DPH by se dostal přes obrat a uskutečněná plnění.

Každou kapitolu by šlo číst v několika úrovních podrobnosti.

| Pohled | Na co odpovídá |
| --- | --- |
| Mapa tématu | Co spolu souvisí? Které údaje z dokladů budu potřebovat a kam se výsledek přenese? |
| Rozhodovací strom | Na co se ptát nejdřív? Kdy je rozhodnuto a kdy musím prověřit výjimku? |
| Graf a hraniční případy | Kde se mění sazba, kde se zastaví odpočet a kde jediná koruna nebo den změní celý režim? |
| Právní podklad | Které znění ustanovení se použilo? Co model počítá, co přebírá jako předpoklad a co vynechává? |

Při změně částky nebo data by se současně posunul bod na grafu, zvýraznila větev stromu
a přepočítaly navazující řádky. Student by si také mohl vytisknout přehled rozhodovacích otázek,
sadu zadání bez nápovědy a samostatný klíč k řešení.

## Jak generovat úlohy

Začínali bychom tím, co má student poznat. Autor lekce by vybral pravidla, předpoklady,
otázky a přípustné obměny příběhu. Generátor by sestavil syntetické vstupy a spustil nad nimi model.
Do sady by zařadil jen případy, u kterých výpočet potvrdil zamýšlený rozdíl nebo shodu.

| Typ zadání | Co si student procvičí |
| --- | --- |
| Těsně pod hranicí, přesně na ní a těsně nad ní | Rozliší dosažení a překročení hranice. |
| Dva příběhy s jediným odlišným údajem | Najde skutečnost, která rozhodla. |
| Stejný výsledek z různých důvodů | Obhájí volbu ustanovení i při správně odhadnutém výsledku. |
| Chybějící údaj v podkladech | Rozpozná, co už lze určit a na co se ještě musí klienta zeptat. |
| Posun data plnění, prodeje nebo podání | Posoudí lhůtu, délku držby nebo účinnost novely. |
| Celý rok podnikatele s více druhy příjmů | Propojí dílčí výpočty, odpočty, slevy a zaplacené zálohy. |

Pro začátečníka by se měnil jeden údaj. Později by dostal podklady bez označení tématu a sám
by musel vybrat příslušné větve. U úlohy se záměrně chybějícím údajem by správnou odpovědí
mohla být otázka na klienta. Po doplnění údaje by student pokračoval v témže příkladu.

## Jak ověřit a vysvětlit řešení

Klíč by vznikl ze stejného vstupu jako zadání. Obsahoval by rozhodné skutečnosti, použitá ustanovení,
mezivýsledky, zaokrouhlení a konečnou odpověď. U každého kroku by šlo otevřít zdroj i související
část učebnice. Při opravování by systém našel první krok, ve kterém se student odchýlil od řešení.
Student by tak poznal, zda zvolil chybný postup, udělal početní chybu, nebo jen přenesl dřívější
chybu do dalších řádků.

Pokrok by se sledoval podle dovedností. Kdo dobře počítá daň, ale opakovaně přehlíží výjimku
z osvobození, dostal by nejprve dvojici případů na tuto výjimku. Později by se stejná otázka
vrátila v jiném příběhu bez nápovědy. Při nácviku ústní části by student vysvětloval postup klientovi
a reagoval na změnu jednoho předpokladu.

### Co znamená ověřené řešení

- **Výpočet** lze zopakovat se stejnými vstupy. Z [ročního dokladu](../vystup.md#doklad-v-json)
  lze převzít částky, řádky, citace, zvolený výklad a případné formulářové korekce.
- **Důkaz v Leanu** může pro všechny vstupy splňující předpoklady potvrdit konkrétní vlastnost,
  například shodu výsledku výukového stromu s původním výpočtem. [Rozsah věty](../vystup.md#věty-k-použitým-pravidlům)
  určuje, na které případy ji lze použít.
- **Nezávislé srovnání** ukáže, jak si model stojí proti zveřejněnému klíči nebo úřednímu příkladu.
  U DPFO už porovnáváme dílčí výpočty s klíči z [jara](../../validation/priklady/kdp-zkousky-2025-jaro.json)
  a [podzimu 2025](../../validation/priklady/kdp-zkousky-2025-podzim.json).

Právní výklad, srozumitelnost zadání a přijatelnost jiné argumentace musí posoudit člověk.
U [otevřených otázek](../otazky.md) by se student mohl učit porovnat důsledky více výkladů.
Pokud by zadání neurčilo, který má použít, klíč by měl připustit odpovídající varianty.

## Co se změní po novele

Po zapracování novely do modelu bychom znovu sestavili dotčené kapitoly, zadání i klíče.
Student by mohl přepnout znění a sledovat, které větve přibyly, které zanikly a u kterých případů
se změnil výsledek. Při posunu hranice by si mohl přepočítat známý případ podle obou znění
a procvičit nové příklady těsně kolem změněné hranice.

## Příprava na zkoušky daňového poradce

Prvním využitím by mohla být příprava na kvalifikační zkoušku Komory daňových poradců ČR.
Na mapě zkušebních okruhů by uchazeč viděl, co už procvičil a kde bude potřebovat další studijní zdroje.

Každá ze [dvou písemných částí zkoušky KDP ČR](https://www.kdpcr.cz/zkousky/podrobnosti) obsahuje tři až čtyři
praktické příklady a teoretický test. Z každého příkladu i z testu je třeba získat alespoň 50 % bodů.
Při zkoušce nanečisto by proto student viděl výsledek každé části zvlášť. Bodování jednotlivých kroků
by bylo cvičné. K úplné simulaci zatím chybí mimo jiné účetnictví, profesní předpisy,
další daně a části daňového řádu i DPH.

Vedle zdaňovacího období je důležitý [právní stav zkoušky](https://www.kdpcr.cz/zkousky/terminy-a-obsah).
Pro jarní písemnou část rozhoduje 1. leden, pro podzimní 1. červenec a pro ústní den konání.
Každá sada by proto uváděla období, rozhodné datum i verzi modelu. Pro daný termín bychom nejdřív ověřili,
že model pokrývá potřebná znění včetně přechodných ustanovení.

## Co jsme vyzkoušeli na registraci k DPH

### Co změní jediná koruna

Grafické studio se sídlem v ČR začalo rok 2026 jako neplátce. Uskutečnilo jen dvě běžné zdanitelné
služby v tuzemsku. Jiné důvody registrace nemá. Částky jsou bez DPH. Každý řádek představuje
samostatné syntetické zadání podle [znění k 1. 1. 2026](../../sources/esbirka/sb-2004-235/2026-01-01.md#-6).

| Služba 15. 4. | Služba 16. 6. | Včasná volba dřívějšího vzniku | Plátcem od | Rozhodující skutečnost |
| ---: | ---: | --- | --- | --- |
| 2 100 000 Kč | 436 500 Kč | Ne | 1. 1. 2027 | Obrat dosáhl přesně vyšší hranice. |
| 2 100 000 Kč | 436 501 Kč | Ne | 17. 6. 2026 | Obrat překročil vyšší hranici. |
| 1 900 000 Kč | 100 001 Kč | Ano | 17. 6. 2026 | Studio si zvolilo den po překročení nižší hranice. |

První dva řádky se liší o korunu. Poslední dva mají stejný výsledek z různých důvodů.
U třetího zadání může student správně vybrat 17. červen a mylně ho vysvětlit překročením vyšší hranice.
Kontrola samotného data by tuhle chybu přehlédla.

### Rozhodovací strom

```mermaid
flowchart TD
    lower{"Překročil tuzemský obrat za kalendářní rok 2 000 000 Kč?"}
    lower -->|Ne| below["Z obratu plátcovství nevzniká"]
    lower -->|Ano| choice{"Zvolilo studio ve včasné přihlášce dřívější vznik?"}
    choice -->|Ano| early["Den po překročení nižší hranice · § 6 odst. 2 písm. a)"]
    choice -->|Ne| upper{"Překročil obrat 2 536 500 Kč?"}
    upper -->|Ano| nextDay["Den po překročení vyšší hranice · § 6 odst. 2 písm. b)"]
    upper -->|Ne| january["1. leden následujícího roku · § 6 odst. 1"]
```

Strom předpokládá [běžné tuzemské služby](../hranice-modelu.md#obrat-pro-registraci-k-dph).
Včasnost volby přebírá ze zadání. Lhůta pro podání přihlášky by mohla být samostatná otázka.
[Porovnání s příklady GFŘ](../../validation/priklady/fs-dph-platcovstvi-2025.json)
zachycuje i následné překročení vyšší hranice.

### Výsledky pokusu

V jednorázovém prototypu jsme připravili 15 variant mapy a 36 cvičných zadání. Den vzniku
plátcovství jsme porovnali mezi [stručným výpočtem](../../model/CzLaw/Dph/Registrace/Model.lean)
a [evidencí dokladů](../dph.md#roční-evidence-a-registrace). V testu jsme prošli všech
576 kombinací zadání, nabízeného data a důvodu. Projekt zatím nemá výukový režim.

Pořadí otázek jsme navrhli ručně. Lean ověřuje, že čtyři větve zapsané níže dávají stejný den jako
`Registration.starts` pro obrat sledovaný od roku 2025. Správnost právního výkladu i shodu popisků
v diagramu s kódem musí posoudit člověk.

<details>
<summary>Důkaz shody a kontrola všech tří zadání v Leanu</summary>

<!-- overit -->
```lean
import CzLaw.Dph.Registrace.Model

open Std.Time CzLaw.Dph.Registrace
namespace StudyMap

inductive Reason where
  | below
  | election (lower : PlainDate)
  | automatic (upper : PlainDate)
  | newYear (lower : PlainDate)
  deriving BEq

def select (r : Registration) (early : Bool) : Reason :=
  match r.lowerCrossing, early, r.upperCrossing with
  | none, _, _ => .below
  | some d, true, _ => .election d
  | some _, false, some d => .automatic d
  | some d, false, none => .newYear d

def Reason.day : Reason → Option PlainDate
  | .below => none
  | .election d | .automatic d => some (d.addDays 1)
  | .newYear d => some (PlainDate.ofYearMonthDayClip (d.year + 1) 1 1)

theorem sameStart (r : Registration) (early : Bool)
    (recent : ∀ d ∈ r.lowerCrossing, 2025 ≤ d.year.toInt) :
    (select r early).day = r.starts early := by
  obtain ⟨_, _, _, lower, upper⟩ := r
  cases lower with
  | none => rfl
  | some d =>
    have h := recent d rfl
    have ne : ¬ d.year.toInt < 2025 := by omega
    cases upper <;> cases early <;> simp [select, Reason.day, Registration.starts, ne]

def april := PlainDate.ofYearMonthDayClip 2026 4 15
def june := PlainDate.ofYearMonthDayClip 2026 6 16
def studio (a b : Rat) (early : Bool) : Reason :=
  select (crossings 2026 [⟨april, a, true⟩, ⟨june, b, true⟩]) early

#guard studio 2100000 436500 false == .newYear april
#guard studio 2100000 436501 false == .automatic june
#guard studio 1900000 100001 true == .election june
#guard (studio 2100000 436500 false).day == some (PlainDate.ofYearMonthDayClip 2027 1 1)
#guard (studio 2100000 436501 false).day == some (PlainDate.ofYearMonthDayClip 2026 6 17)
#guard (studio 1900000 100001 true).day == some (PlainDate.ofYearMonthDayClip 2026 6 17)

end StudyMap
```

</details>

## Na čem by šlo stavět

| Co už máme | Co by bylo potřeba doplnit pro výuku |
| --- | --- |
| [Pravidla, předpoklady a citace](../../model/CzLaw/README.md) | Osnovu, pořadí otázek, vysvětlení pro studenta a vazby mezi kapitolami. |
| [Scénáře a odvozené varianty](../scenare.md) | Šablony příběhů a výběr vstupů podle dovednosti, kterou má příklad prověřit. |
| [Hledání hranic](../nastroje.md#rezervy-do-zákonných-hranic) a [průběh odvodů](../nastroje.md#průběh-odvodů-přes-rozsah-příjmu) | Propojení grafu s otázkami ve stromu a s příklady z obou stran zlomu. |
| [Doklad a důkazy](../vystup.md#věty-k-použitým-pravidlům) | Klíč po krocích, vysvětlení typických omylů a výběr další úlohy podle předchozích odpovědí. |

Pořadí, v jakém program volá funkce, může být jiné než pořadí, v jakém se má poradce ptát klienta.
U výukového stromu navrženého pro studenta bychom proto ověřovali shodu s výpočtem jako u DPH.
Větev, pro kterou nedokážeme sestavit příklad, může upozornit i na chybějící vstup nebo mezeru v modelu.

## Jak poznat, že výuka pomáhá

Pokus s DPH ověřil technickou proveditelnost jedné lekce. Přínos pro studenta bychom mohli
vyzkoušet na třech postupně složitějších tématech.

1. **Registrace k DPH.** Rozliší student po procvičení den vzniku plátcovství a lhůtu pro přihlášku
   i při jiných datech plnění?
2. **Cenné papíry.** Pomocí [analýzy citlivosti](../nastroje.md#citlivost-varianty) změníme cenu
   o korunu nebo posuneme převod o den. Pozná student, kdy si potřebuje vyžádat chybějící datum nabytí?
3. **Souhrnný příklad DPFO.** Dokáže u podnikatele s více druhy příjmů bez nápovědy posoudit
   stejný prodej a promítnout ho do celého přiznání?

Po čase by student dostal nové zadání se stejným rozhodovacím problémem. Porovnali bychom,
zda našel správné ustanovení, odůvodnil jeho použití a dopočítal výsledek bez pomoci.
