# [backlog_dpfo_derivaty] Deriváty jako samostatný druh příjmu v § 10

Základ z opcí a futures dnes vzniká celý mimo model. Doplnit souhrnný druh `ostatni.derivaty` podle
[§ 10 odst. 1 a 4 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-10) a pokynů k příloze č. 2, které cituje
[otázka 5](../doc/otazky.md#5-kryptoaktiva-jako-druh-příjmu-v--10).

- Přijmout roční příjmy a výdaje v haléřích. Ztrátu druhu omezit podle § 10 odst. 4 a nezapočítat ji proti cenným
  papírům ani kryptoaktivům.
- Zařazení příjmu a rok, do kterého patří, převzít ze vstupu s citací `.input`. Párování obchodů, přesah let
  a kurzy zůstávají před vstupem.
- Tři volby, které mění výsledek, zavést jako pojmenované výklady s přepínačem a porovnat je přes `diff`:
  opce a futures jako jeden druh, nebo dva. Náklad na uzavření vypsané opce v roce platby, nebo v roce prémie.
  Prémie přiřazené opce zvlášť, nebo v ceně akcií. Otevřené body zapsat do [výkladových otázek](../doc/otazky.md).
- Přepínač výkladu je nový prvek vstupu. Doklad dnes výklady jen
  [jmenuje](../doc/hranice-modelu.md#identifikátory-výkladů-v-dokladu). Rozhodnout o něm v ADR podle
  [pravidel verzování scénářů](../adrs/0017-2026-12-15-verze-scenaru.md). U souhrnného vstupu rozhodují druhá a třetí
  volba o částkách ještě před vstupem, přepínač proto potřebuje dotčené částky rozepsané.
- Jako první vnější případ převést tabulku č. 8 [podzimní zkoušky KDP](../validation/priklady/kdp-zkousky-2025-podzim.json)
  z `mimoModel` mezi případy. Doplnit hranice modelu, katalog polí a rozpis přílohy č. 2 v [návodu pro EPO](../doc/epo.md).
