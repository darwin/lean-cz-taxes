# Prodej akcií z opce po částech

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_opce_prodej_po_castech`

U [přímo nabytých akcií](../doc/vstup/prijmy.md#spárované-prodeje-akcií) už lze k prodané části přiřadit
nákup. U [akcií z opce](../doc/kontrakty.md#vypořádání-akciemi) dnes jedna dávka připouští nejvýše
jeden prodej celého množství. Při prodeji části dávky kontrola hlásí nesoulad ID nebo počtu akcií.
Cílem je postupný prodej jedné dávky po uplatnění koupeného callu nebo
přiřazení vypsaného putu.

## Rozsah

- Rozšířit [evidenci dávky](../model/CzViews/Zdp/Dpfo/Stock.lean) o jednotlivé prodeje s vlastními ID,
  daty převodu a úhrady, počty kusů, tržbami a poplatky. Přenášet počet neprodaných akcií
  a zůstatek nákladů přes roky 2025–2027. Zachovat datum původního nabytí.
- U každého výkladu doložit rozdělení pořizovací ceny a společných nákladů. V hypotéze `premieUAkcii`
  zohlednit prémii právě jednou. Oddělit poplatek konkrétního prodeje a rozdělení haléřového zbytku.
  Párování různých nákupů bez podkladů, štěpení akcií a přeměny ponechat mimo rozsah.
- Každou část předat [stávajícím testům pro akcie](../model/CzLaw/Zdp/Dpfo/Securities.lean) se všemi
  ostatními prodeji daného roku. Odmítnout duplicitní vykázání stejného prodeje ve výpisu.
  [Částečné uzavření kontraktu](backlog_dpfo_kontrakty_castecne_uzavreni.md) je odlišný případ.

## Ověření

- V [příkladu přiřazení](../examples/scenare/prirazeni.md) prodat ze 100 akcií nejprve 40 a potom
  60. Při poměrném rozdělení ceny 200 000 Kč a přijaté prémii 10 000 Kč ověřit ve větvi `premieUAkcii`
  částky 76 000 Kč a 114 000 Kč, bez připojení prémie 80 000 Kč a 120 000 Kč.
- Pro stejné podmínky ověřit shodu součtů s prodejem celé dávky. Zvlášť ověřit přelom roku a prodeje
  před a po časovém testu. V Leanu doložit zachování počtu kusů a součtu rozdělených nákladů
  včetně neprodané části. Prodej 101. kusu musí kontrola zachytit.
