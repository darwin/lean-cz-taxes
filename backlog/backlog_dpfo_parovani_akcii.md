# Párování nákupů a prodejů akcií

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_parovani_akcii`

U každého [prodeje z výpisu](../doc/vstup/prijmy.md#spárované-prodeje-akcií) určuje nákup, jeho cenu i poplatky uživatel. Počet kusů model nezná. Když někdo přiřadí
stejný nákup ke dvěma prodejům, uzná se jako výdaj dvakrát.

## Rozsah

- Přijmout tabulku nákupů včetně minulých let a tabulku prodejů. V obou uvést titul, účet, den, počet kusů, cenu, měnu a
  poplatky. Prodané kusy přiřadit podle zvoleného pravidla, ruční přiřazení zachovat.
- Cenu a poplatky částečně prodaného nákupu rozdělit beze zbytku. Vyjít z `Event.divide` u [kontraktů](../model/CzViews/Zdp/Dpfo/Events.lean).
- Vypsat neprodané kusy a převzít je do dalšího roku. Kusy uplatněné v dřívějším přiznání už znovu nepoužít. Prodej, ke
  kterému chybí nákup, odmítnout.
- Zohlednit doložené štěpení, spojení a přejmenování titulu. Při štěpení a spojení se časový test podle [stanoviska GFŘ](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/zapis_KV_KDP_2018-11-14.pdf#page=14)
  nepřerušuje, zůstane-li celková jmenovitá hodnota stejná.
- Ostatní přeměny, [akcie z opcí](backlog_dpfo_opce_prodej_po_castech.md) a čtení původních výpisů jednotlivých brokerů ponechat mimo rozsah.

## Pořadí prodaných kusů

Pravidlo pro pořadí jsme 30. 12. 2026 nenašli v [§ 4 odst. 1 písm. t) a u)](../sources/esbirka/sb-1992-586/2026-08-01.md#-4) ani v [§ 10 odst. 5 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-10). Neuvádí ho ani
[pokyn D-59](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf). Web [E15](https://www.e15.cz/zdaneni-akcii-dividend-danove-priznani-2026) píše pro časový test o prodeji od nejstaršího nákupu (FIFO), advokátní kancelář [ARROWS](https://arws.cz/novinky-v-arrows/zdaneni-investicnich-prijmu-2026)
připouští FIFO i vážený průměr.

- Nejdřív založit [výkladovou otázku](../doc/otazky.md#správa-otázek) a dohledat metodiku nebo rozsudek.
- Pravidla vést v [CzViews](../model/CzViews/README.md) s předpoklady. Jako výchozí navrhujeme FIFO, jiné, třeba LIFO, jen na výslovnou volbu.
- Určit, jestli se kusy párují na každém účtu zvlášť, nebo u všech brokerů společně, a jestli lze pravidlo mezi roky
  změnit.

## Ověření

- Koupit 10 kusů po 100 Kč, později 10 kusů po 200 Kč a potom prodat 15 kusů. Podle FIFO činí náklad 2 000 Kč a zbude 5
  kusů za 1 000 Kč. Podle LIFO činí 2 500 Kč a zbude 5 kusů za 500 Kč. Prodej 21 kusů musí skončit chybou.
- V Leanu doložit zachování počtu kusů, ceny i poplatků včetně neprodané části. Žádný kus nesmí vstoupit do dvou
  prodejů.
- Vyzkoušet prodej, ve kterém časový test splní jen část kusů, prodeje ve dvou letech a štěpení mezi nákupem a prodejem.
- Výsledek porovnat s ručním přiřazením v [ukázce](../examples/scenare/broker.md).
