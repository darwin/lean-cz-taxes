# Ocenění akcií navázaných na opci k 31. 12. 2024

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_opce_oceneni_2024`

[Běžný prodej z výpisu](../doc/vstup/prijmy.md#spárované-prodeje-akcií) i
[ruční prodej](../doc/vstup/ostatni.md#akcie-podle-data-nabytí) už podporují `trzniHodnota2024`.
U [dávky přiřazené k opci](../model/CzViews/Zdp/Dpfo/Stock.lean) zatím tento údaj při převodu do
`ShareSale` chybí. [Čtečka kontraktů](../model/CzTax/Broker/Contracts.lean) hlásí `trzniHodnota2024` jako
neznámý klíč. Jde zejména o dříve držené akcie prodané při uplatnění koupeného putu nebo
přiřazení vypsaného callu.

## Rozsah

- Pro převody roku 2025 ověřit podmínky podle
  [§ 10 odst. 9 ZDP](../sources/esbirka/sb-1992-586/2025-01-01.md#-10) a návaznost na společný strop.
  Převzít doloženou hodnotu k 31. prosinci 2024 v Kč za převáděné akcie, s ID dávky a zdrojem.
  Cenu neodhadovat z realizační ceny opce ani z kurzu k jinému dni.
- Ponechat volbu mezi skutečnou cenou a doloženým oceněním. Zachovat skutečný tok a původní datum
  nabytí. V dokladu oddělit zvolenou cenu, prémii a poplatky. Prověřit jejich souběh s výkladem
  `premieUAkcii` a výluku pro budoucí převod podle [podkladů k opci](../doc/derivaty.md#přiřazení-a-uplatnění-opce).
- Použít [společný výpočet pro akcie](../model/CzLaw/Zdp/Dpfo/Securities.lean). Nejprve ověřit celou dávku.
  Při [prodeji po částech](backlog_dpfo_opce_prodej_po_castech.md) hlídat, že se neuplatní hodnota celé
  dávky opakovaně.

## Ověření

- Za rok 2025 porovnat s ručně zadaným prodejem stejné dlouhodobé dávky. Použít tržbu 50 mil. Kč,
  původní cenu 12 mil. Kč a doložené ocenění 20 mil. Kč. Při stejných ostatních položkách ověřit
  změnu uznaných výdajů, shodu tržby a toku i výsledek po společném stropu.
- Ověřit i převod pod stropem, nesplněný časový test, pozdější nabytí a roky 2026 a 2027.
  Nepoužitelná volba nesmí tiše změnit výpočet. Bez volby zachovat dosavadní chování.
