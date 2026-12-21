# [backlog_2024_zdroje] Znění předpisů a parametry pro rok 2024

Podle [postupu pro další období](../doc/vyvoj.md#jak-přidat-zdaňovací-období) vybrat z dávky
[e-Sbírky](../sources/README.md) znění účinná k 1. lednu i změny během roku. ZDP má pět podob.
Převzít použitelná starší znění, doplnit chybějící otisky a ověřit obnovu ze stejných archivů.

- Dohledat také prováděcí předpisy k průměrné a minimální mzdě a přechodná ustanovení.
  U dohod prověřit, zda hranici určuje přímo zákon.
- V [parametrech](../model/CzLaw/Zdp/Dpfo/Params.lean) zavést vyhlášené období a rozšířit rozbor případů
  v důkazech. Zachovat výchozí rok i omezení odhadů.
- Při zapojení období do manifestu projít změněné citace po jednotlivých předpisech.
  Při postupném zpřístupňování výpočtů ověřit odmítnutí dosud nepodporovaných kombinací.
  Porovnat rok v hlavičce, dokladu a seznamech období v CLI.
