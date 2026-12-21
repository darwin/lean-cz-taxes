# [backlog_odkazy_ustanoveni] Kontrola odkazů mezi ustanoveními

Projít odkazy typu „podle § 34 odst. 4“ v textech předpisů a ověřit, že cíl v témže znění existuje. U ustanovení,
která citujeme jako oporu pravidla, zjistit, zda model zohledňuje i to, na co odkazují.

## Výchozí stav

[Kontrola citací](../tools/check_quotes.py) ověřuje doslovné znění úryvků. Odkazy uvnitř textu nesleduje.
Jediný osiřelý odkaz, [§ 35c odst. 7](../doc/otazky.md#7-osiřelý-odkaz-v--35c-odst-7), hlídá
[samostatná kontrola](../tools/findings.py).

Zkušební průchod 21. 12. 2026 četl odkazy na paragrafy a odstavce včetně výčtů a relativních odkazů „podle odstavce 3“:

| Předpis | Znění | Odkazy | Bez cíle v témže znění |
| --- | --- | ---: | ---: |
| Zákon č. 586/1992 Sb. | 1. 8. 2026 | 1532 | 4 |
| Zákon č. 589/1992 Sb. | 1. 11. 2026 | 434 | 8 |
| Zákon č. 592/1992 Sb. | 1. 11. 2026 | 229 | 1 |
| Zákon č. 235/2004 Sb. | 1. 1. 2026 | 1439 | 1 |

- Skutečné nálezy jsou dva. § 23a odst. 5 písm. c) a § 23c odst. 8 písm. c) zákona o daních z příjmů odkazují
  na § 34 odst. 5. Ten ve znění od 1. 1. 2026 chybí, v posledním znění roku 2025 ještě je. První z nich eviduje i
  [příbuzný projekt](../doc/pribuzne-projekty.md).
- Ostatní případy vznikly chybným čtením výčtu, odkazem na jiný zákon nebo přechodným ustanovením,
  které záměrně míří na dřívější znění.
- Citovaná pravidla odkazovala na 15 odstavců zákona o daních z příjmů, které model necitoval. Ruční kontrola
  22. 12. 2026 mezi nimi našla dvě chyby výpočtu, obě jsou opravené.

| Odstavec | Výsledek ruční kontroly |
| --- | --- |
| § 30e odst. 5 | Chyba. Zhodnocení auta s mimořádnými odpisy nepřebíralo jeho poměr. |
| § 38k odst. 7 | Chyba. Dodatečné prohlášení nešlo zadat a model hlásil povinnost podat přiznání. |
| § 32 odst. 4 | Omezení doplněné do [hranic modelu](../doc/hranice-modelu.md#daň-z-příjmů-právnických-osob). |
| § 38k odst. 1, 4 a 5 | Lhůty a doložení nároku přebíráme ze vstupu, doplněno do hranic modelu. |
| § 6 odst. 1, § 7 odst. 1, § 9 odst. 1 | Druh příjmu určuje uživatel, doplněno do hranic modelu. |
| § 38ch odst. 4 | Roční zúčtování zaměstnavatele je mimo výpočet, omezení už bylo uvedené. |
| § 30f odst. 1 a 5 | Leasing je mimo výpočet, omezení už bylo uvedené. Nově i citované. |
| § 2 odst. 2, § 6 odst. 5 | Počítáme jen rezidenta bez příjmů ze zaměstnání v zahraničí, omezení už bylo uvedené. |
| § 36 odst. 8 | Existuje jen ve znění pro rok 2020 a týká se nerezidentů. Výsledek neovlivní. |

## Rozsah

- Vytáhnout z textu odkaz, jeho umístění a cíl. Rozlišit týž předpis, jiný předpis a záměrný odkaz na dřívější znění.
  Nerozpoznaný tvar vypsat, ne přeskočit.
- Existenci cíle v osnově znění ověřit v Leanu. Python smí odkazy a osnovu jen připravit.
- U citovaných pravidel vypsat odkazy na ustanovení, která model necituje. Ke každému doplnit citaci,
  omezení v [hranicích modelu](../doc/hranice-modelu.md) nebo důvod, proč výpočet neovlivní.
- Známé osiřelé odkazy evidovat s důvodem. Nový nález i zánik známého nálezu musí kontrola ohlásit.
- Posoudit, zda sem přesunout i hlídání § 35c odst. 7. Tam cíl existuje a změnil se jen jeho obsah,
  takže samotná existence odstavce nestačí.

## Ověření

- Kontrola najde oba odkazy na § 34 odst. 5 ve znění od 1. 1. 2026 a ve znění od 1. 10. 2025 je nehlásí.
- Umělý text pokryje výčet „odst. 4 a 5“, rozsah „1 až 3“, relativní odkaz, odkaz na jiný zákon
  a přechodné ustanovení.
- Doba běhu `just check` se znatelně neprodlouží. Počty odkazů a výjimek kontrola vypíše.

## Zdroje

- [Znění předpisů z e-Sbírky](../sources/esbirka/) s cestou ke každému ustanovení
- [Postupy příbuzných projektů](../doc/pribuzne-projekty.md)
