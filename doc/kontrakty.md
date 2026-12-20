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
