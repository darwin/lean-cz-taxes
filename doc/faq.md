# Časté otázky a řešení problémů

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Šablony](podklady.md) · [Jak číst výsledky](vystup.md) · [Řešení problémů](#řešení-problémů)

## Slovníček

| Pojem | Význam při zadávání scénáře |
| --- | --- |
| DPFO | Daň z příjmů fyzických osob. Roční doklad uvádí zvlášť daň i pojistné. |
| DPPO | [Daň z příjmů právnických osob](dppo.md). Pro samostatný výpočet firmy použijte `alenka-model dppo`. |
| DPH | Daň z přidané hodnoty. [Evidence dokladů](dph.md) včetně služeb přes hranice má vlastní příkaz `alenka dph`. |
| OSVČ | Osoba samostatně výdělečně činná. Pro pojistné záleží také na druhu činnosti a počtu měsíců. |
| Výdajový paušál | Výdaje určené procentem z příjmu. Pro podnikání zvolte `osvc.vydaje = "pausal"`. |
| Paušální režim | Volba pásma a měsíčních záloh. Zadejte `pausalniRezim.pasmo` a ověřte [předpoklady](hranice-modelu.md#paušální-režim). |
| Skutečné daňové výdaje | Uznatelná částka pro výpočet základu, u podnikání `osvc.skutecneVydaje`. Skutečně zaplacené peníze patří do `tok.zaplaceno`. |
| Základ daně | Částka, ze které se po příslušných úpravách počítá daň. `zaklad` u varianty má jiný význam, odkazuje na jejího rodiče. |
| Vyměřovací základ | Částka pro výpočet pojistného. Mohou ji změnit například minima. [Ukázka na 40 haléřích](halere.md) |
| Odpočet, sleva a bonus | Odpočet snižuje základ daně. Sleva snižuje daň. Nárok na bonus může ovlivnit výsledek i po vyčerpání daně. |
| EPO | Elektronická podání pro finanční správu. [Příkazy EPO](epo.md) porovnají rozepsané i podané přiznání fyzické osoby se scénářem, podané přepočítají i bez něj, připraví návod i nové XML. Nic neodesílají. |
| OBZP | Osoba bez zdanitelných příjmů pro účely zdravotního pojištění. [Předpoklady výpočtu](hranice-modelu.md#zdravotní-pojistné-obzp) |

## Na co se uživatelé často ptají

### Stačí mi roční hrubá mzda?

Pro roční daň z běžné mzdy ano. Většinou stačí i na to, [o kolik se liší odvody](scenare.md#když-znám-jen-roční-mzdu)
dvou variant se stejnou mzdou. Pro pojistné u jednoho zaměstnavatele zadejte `mzdyPoMesicich`
a ověřte doplatek do minima. Samostatnou DPP lze zadat přes `dpp`. Pro DPČ, souběh plátců
nebo část měsíce použijte `prace`. Stejnou mzdu zadejte jen jednou.
[Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody)

### Proč vidím u doplatku pomlčku?

Zkontrolujte `platbyDane` a to, zda pro danou variantu řádek platí.
[Výpočet přeplatku](vystup.md#proč-přeplatek-nesnižuje-roční-daň) ukazuje stejnou roční daň
se zadanými zálohami i bez nich.

### Musím znát všechny částky předem?

Neznámý údaj označte `?` a odhad třeba `~36 000 Kč`. Příkaz `otazky` oba druhy vypíše.
Pomocí [`--pripravene` nebo `--varianta`](scenare.md#výběr-ročních-variant) spočítáte i dokončené varianty
vedle rozpracovaných.
Chcete-li prozkoumat rozpětí, zadejte dvě pojmenované hypotézy. Při plánování tržeb
pro podporovaný rok stačí běžné pole příjmu. `odhad` u ročního výpočtu slouží
pro [nevyhlášené parametry roku](vstup/roky.md#rok-bez-vyhlášených-parametrů).

### Co je doložené, když kontrola projde?

`over` potvrdí, že scénář lze zpracovat. Počet měsíců, uznatelnost výdajů a další
[předpoklady](hranice-modelu.md) musíte doložit vy. [Ověření modelu](overeni.md)
vysvětluje, co navíc dokládají citace, věty a porovnání s formuláři.

## Řešení problémů

Jestli selhává i dodaný příklad, spusťte `./alenka diagnostika`. Předávaný výpis
`./alenka --version` určí verzi projektu a konkrétní sestavení bez údajů ze scénáře.
[Instalace](rychly-start.md#instalace)

Spusťte `./alenka over CESTA.md`. V terminálu hledejte u chyby položku `Místo` se souborem,
řádkem a sloupcem. V [původním výpisu](scenare.md#výstup-v-terminálu) jsou na začátku zprávy.
Při použití `--json` čtěte pole `chyby` na standardním chybovém výstupu.

| Co vidíte | Co zkontrolovat |
| --- | --- |
| `diagnostika` hlásí změnu zdrojů nebo chybějící záznam | Po [aktualizaci](rychly-start.md#aktualizace) spusťte v kořeni projektu `./alenka sestav`. |
| Chybí `lake`, nesedí verze Leanu nebo sestavení selhalo | Podle [kontroly instalace](rychly-start.md#kontrola-instalace) ověřte cestu a verzi nástrojů. |
| Chybějící údaj, `druh = chybi` | V `otazky --json` zkontrolujte `chybi` a doplňte označená `?` i ve vložených podkladech. U zápočtu může být částka známá, ale v `otevreneVyklady` čeká na [potvrzení celých Kč](vstup/prijmy.md#porovnání-celých-korun). |
| Nesouhlasí [verze zápisu](scenare.md#verze-zápisu) | Zkontrolujte soubor i odkaz uvedený v chybě. Bez hlavičky platí verze 1. Pro jinou verzi vyhledejte odpovídající vydání nástroje a postup migrace. |
| Chybí hlavička nebo varianta | V bloku `alenka` uveďte po `verze 1` řádek `rok 2026` a pak `varianta "Plán"`. Samotné nadpisy v próze se nepočítají. |
| Kolize polí | Zkontrolujte obě uvedená místa. Objekt a jeho podřízené pole nelze zadat zároveň. Výjimku ze společného podkladu vložte do odvozené varianty. |
| Neznámý základ nebo opakovaný název | Rodiče zapište před potomka. Zkontrolujte přesný název včetně velikosti písmen. |
| Varianty nelze spojit | Obě určují totéž pole a každá jinak. Pod hlavičku složené varianty zapište výslednou hodnotu pomocí `=`. [Co se spojí samo](scenare.md#skládání-variant) |
| Pole nelze odebrat | `odeber` vyžaduje skutečně zadané nebo zděděné pole. Výchozí hodnotu modelu v podkladu nenajdete. |
| Cyklus v podkladech | Sledujte řetěz `pouzij` a odstraňte zpětný odkaz. Společná pole přesuňte do samostatného souboru. |
| Podklad je mimo kořen | Použijte relativní cestu. Pro `pouzij` je přípona `.md`, pro `prevezmi` také `.json` se snímkem, pro import dokladů `.csv`. Pro sousední složky nastavte `--koren` na jejich společný adresář. Kontroluje se i cíl symbolického odkazu. |
| Chybí pole nebo nesedí typ | Příkaz `./alenka katalog firma mzda.jan --json` ukáže [možné zápisy](gramatika/v1.md) mzdy u firmy. Vynechte ID firmy, ID příjemce ponechte. |
| Výsledek se překvapivě změnil i jinde | Příkaz `ukaz` dohledá společný zdroj. `porovnej` srovnává s přímým rodičem. Hodnota s `+=` nebo `-=` se posune s každou úpravou základu. Seznam zapsaný pomocí `=` nebo `:` nahradí celý původní. |
| Chybí měsíční rozpis v řadě let | Přečtěte `poznamky` a ověřte podklady k přehledům včetně `mesicPrehledu`. Roční částka může být známá i bez rozpisu. |

Pokud chyba trvá, [připravte hlášení na smyšleném příkladu](../CONTRIBUTING.md#jak-nahlásit-chybu).

[Pravidla zápisu](scenare.md) · [Rozcestník](README.md)
