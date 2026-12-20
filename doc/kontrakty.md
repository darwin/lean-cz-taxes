# Kontrola opčních a futures kontraktů

Začněte [syntetickým výpisem](../examples/scenare/kontrakty.md). Zkontrolujte, které pozice se podařilo
spojit, podle čeho a jaký byl jejich skutečný tok. K této kontrole nepotřebujete vybrat daňový výklad.

```sh
./cz-tax kontrakty examples/scenare/kontrakty.md --json
./cz-tax kontrakty examples/scenare/kontrakty.md --strict
```

V `pozice` najdete ID otevření a uzavření. `prepocet` ukáže částky v Kč po událostech a poplatcích,
`puvod` zdroj včetně řádku a sloupce CSV. Při chybě jedné pozice najdete její ID a důvod ve `vynechane`.
Zbytek má `dilciTok`, úplné `celkem` je `null`. Přepínač `--strict` vyžaduje úplnost.
V [propojeném plánu](propojene-scenare.md) lze vybrat osobu přes `--subjekt ID`.

## Co připravit z výpisu

Uveďte `broker.metodaKurzu` a doložte všechny počáteční pozice pomocí `broker.uplnyPocatek = ano`.
Použijte zkrácený místní CSV bez osobních údajů. V `broker.kontrakty` může mít každý řádek
[vlastní ID](../examples/scenare/kontrakty/udalosti.csv). Při ručním zápisu odpovídá např.
`broker.kontrakty.koupe.castka` buňce `castka` v řádku `koupe`. Tak lze opravit i jedinou platbu ve variantě.

| Pole | Co doložit |
| --- | --- |
| `id`, `kontrakt` | Jedinečné ID události a společné ID jedné celé pozice. |
| `nastroj`, `role`, `mnozstvi` | `put`, `call` nebo `future`, `dlouha` nebo `kratka`, kladný počet kontraktů. |
| `obchod`, `narok`, `den`, `vyporadani` | Den obchodu, vzniku nároku, platby a vypořádání ve formátu RRRR-MM-DD. |
| `castka`, `mena`, `kurz`, `jednotek` | Hrubá nezáporná platba za celé množství. Pro Kč použijte CZK, 1, 1. |
| `smer`, `definitivni`, `pravidla` | `prijem`, `vydaj` nebo při nule `zadny`, potvrzení konečnosti pohybu a označení dokladu o mechanismu. |
| `bezPoplatku` | Při `ne` připojte [poplatky](../examples/scenare/kontrakty/poplatky.csv), každý se samostatným ID a odkazem `udalost`. |

`plneni` odvodíte z pravidel konkrétního trhu. Po `otevreni` rozlište skutečný `prevod` koupeného práva,
protisměrné `uzavreni`, doloženou `expirace` s nulou, `uplatneni` držitelem či `prirazeni` vypisovateli.
U posledních dvou uveďte `akcie` a `pocetAkcii`, stejná pole patří k návaznému `prodejAkcii` či původnímu
`nakupAkcii`. U futures odlište `denni` a poslední `konecne` vyrovnání. Nepřičítejte znovu `souhrn`.
`zajisteni`, průběžné přecenění, částečné uzavření a více částí pod ID `strategie` vyžadují samostatné posouzení.

Poplatky ze samostatného `broker.nakladyKontraktu` se připojí k řádku jako `nakladyKontraktu.ID`.
Pro každou platbu platí [kontroly kurzu](vstup/prijmy.md#výpis-brokera).
Přehled ukazuje pohyby z těchto kontraktů před českou daní. U osoby ještě potvrďte skutečné pohyby
podle [pravidel toku](../adrs/0024-2026-12-20-tok-brokera.md). Odstraňte odpovídající ruční částky z `dalsiTok`.

## Porovnání dopadu na daň

```sh
./cz-tax vyklady examples/scenare/kontrakty.md --ucel dan --obe-korekce --strict
```

K výpisu doložte ještě `broker.dalsiZbytkove.prijmy` a `broker.dalsiZbytkove.vydaje` za ostatní plnění
téhož zbytkového druhu v daném roce. I nulové úhrny potvrďte výslovně. Uveďte i případná
[kryptoaktiva](vstup/ostatni.md). Vynechte `ostatni.derivaty` a `ostatni.skupinyDerivatu`.
Pro výpočet jedné větve slouží např. `volbaVykladu.kontrakty = "derivatives.contracts.mechanism"`.
Uložená volba v porovnání jen označí větev. Na ní závislé hodnoty nelze převzít do EPO.

Úplné ID tvoří `derivatives.contracts.` a název v tabulce. Žádná volba není výchozí. Jde o pracovní
hypotézy k [otevřené otázce 17](otazky.md#17-deriváty-v--10) pro soukromé obchody mimo zaměstnání.

| Název | Předpoklad a jeho dopad v syntetickém příkladu |
| --- | --- |
| `mechanism` | Převod práva sdílí bod 3 se zdanitelnými převody kryptoaktiv. Ztráta z futures zůstane zvlášť. Základ z těchto obchodů je 100 000 Kč a celková daň 72 510 Kč. |
| `portfolio` | Kontrolní pokus společně omezí výdaje všech derivátů bez osvobození. Příspěvek je 60 000 Kč a daň 66 510 Kč. |
| `expiry` | Při expiraci koupené opce navíc zkusí výdaj i bez přímého příjmu ve zbytkovém druhu. V prvních dvou větvích je takový výdaj vyřazen před omezením ztráty. |

U `mechanism` a `expiry` patří vznik závazku, protisměrný obchod bez převodu práva a konečná peněžní
plnění do zbytkového druhu. Ten má v roce 2025 písmeno q), v dalších dvou letech r). Uvažované osvobození
se kontroluje před odečtením výdajů. Při prémii 40 000 Kč a dalších 10 000 Kč je celý úhrn osvobozený.
Při dalších 15 000 Kč se posuzuje všech 55 000 Kč. U bodu 3 naopak nevstupuje převod práva
do limitu kryptoaktiv. Ke zdanitelným převodům se přidá až po jejich vlastních testech.

V `pouziteVyklady` dohledáte přiřazení událostí a poplatků do druhů, osvobození, odmítnuté výdaje a oporu.
Řádky `bod 3` zahrnují i přidané převody práv. Řádky `derivaty` uvádějí samostatně počítané druhy po osvobození.
Při neúplném výpisu použijte `kontrakty` pro výčet vynechaných pozic. Daň a doporučení pro celé portfolio
nelze v takové situaci spolehlivě určit.

## Přelom let

V [řadě let](../examples/scenare/premie.md) zadejte každou událost právě jednou. U jednoho kontraktu
zachovejte ID, u propojené osoby také její ID. V jejím případě převezměte roční plány příkazem `prevezmi`.
V každém roce potvrďte úplnost, metodu kurzu i další zbytkové příjmy. Konkrétní volbu pro `years` zadejte
v každém dotčeném roce znovu a shodně. Pro porovnání ji vynechte.

U otevření opce z více období uveďte `puvodniZdaneni` podle skutečného přiznání. Rozlište `nepodano`,
`zdaneno`, `osvobozeno` a `nezahrnuto`. Poslední možnost vyjadřuje doložené nezahrnutí, chybějící údaj zůstává
otevřený. Toto pole popisuje minulost. Výpočet pracuje se zvolenou hypotézou i pro dřívější rok.

```sh
./cz-tax kontrakty examples/scenare/premie.md --strict
./cz-tax years examples/scenare/premie.md --ucel dan
./cz-tax diff examples/scenare/premie.md --vyklady --ucel dan --obe-korekce --strict
```

Příkaz `vyklady` dává stejné porovnání jako `diff --vyklady`. Každý výklad počítá samostatnou řadu
včetně obvyklých ročních přenosů. `historie` ukazuje zdrojové roky jednotlivých událostí.
Roční úhrny, volba a nevyužité výdaje derivátů se nepřenášejí. Jeden výpis nelze zadat podruhé.
Při pozdějším doplnění uzavření vytvořte [nový snímek](podklady.md#snímek-porovnání-výkladů).
Pro porovnání je třeba jeden investor s navazujícími doklady ve všech počítaných letech.

| Předpoklad u vypsané opce | Daň 2025 | Daň 2026 | Celkem |
| --- | ---: | ---: | ---: |
| `mechanism` a kontrolní `portfolio` podle plateb | 71 160 | 59 160 | 130 320 |
| `premium-year` přiřadí odkup k původní prémii | 66 660 | 59 160 | 125 820 |
| `closure` přiřadí všechna plnění k uzavření | 59 160 | 66 660 | 125 820 |

Tok zůstává +80 000 Kč v roce 2025 a −30 000 Kč v roce 2026. Poslední dvě možnosti jsou modelové pokusy.
V prvním z nich by při již zdaněné celé prémii bylo třeba řešit změnu roku 2025 o 4 500 Kč, ve druhém
o 12 000 Kč a současně vykázání výsledku v roce 2026. Doklad označí potřebu ověřit původní přiznání.
Nerozhoduje o přípustnosti ani lhůtě opravy. U futures porovnejte definitivní denní platby s pokusem
`closure`. Blokované prostředky do této volby nevstupují.
