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
- Citovaná pravidla odkazovala na 15 odstavců zákona o daních z příjmů a 12 odstavců zákonů o DPH a pojistném,
  které model necitoval. Ruční kontrola 22. 12. 2026 mezi nimi našla tři chyby výpočtu, všechny jsou opravené.

Zákon o daních z příjmů:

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

DPH a pojistné:

| Odstavec | Výsledek ruční kontroly |
| --- | --- |
| § 17 odst. 2 a 4 zákona č. 155/1995 Sb. | Chyba. Odhad roku neměnil rozhodnou částku vedlejší činnosti podle zadané mzdy. Hodnoty vyhlášených let citujeme z nařízení vlády. |
| § 13 odst. 7 zákona č. 235/2004 Sb. (do 31. 8. 2020 odst. 9) | Drobný dárek a vzorek se zadává s účelem `plny`. Doplněno do [návodu](../doc/dph.md#odpočty-a-přiznání) a citací. |
| § 13 odst. 1 zákona č. 235/2004 Sb. | Zda jde o dodání zboží, určuje uživatel, doplněno do [hranic modelu](../doc/hranice-modelu.md#doklady-odpočet-a-platby). |
| § 36 odst. 6 zákona č. 235/2004 Sb. | Plnění bez peněžní úplaty je mimo výpočet, doplněno do hranic modelu. |
| § 74 odst. 2 zákona č. 235/2004 Sb. | Propadlou zálohu lze zadat jako storno. Doplněn návod, omezení a test. |
| § 74 odst. 3 zákona č. 235/2004 Sb. | Poukazy jsou mimo výpočet, doplněno do hranic modelu. |
| § 13a odst. 7 a 8 zákona č. 589/1992 Sb. | Druh činnosti v měsíci přebíráme ze vstupu, omezení už bylo uvedené. |
| § 3 odst. 3 zákona č. 589/1992 Sb. | Účast zaměstnance na pojištění počítá samostatné pravidlo. Výsledek neovlivní. |
| § 9 odst. 6 zákona č. 589/1992 Sb. | Falešný nález. Odkaz míří na zákon č. 155/1995 Sb., kde je odstavec citovaný. |

Kontrola odhalila také dvě citace, které po přečíslování mířily na jiné pravidlo, výpočet byl v obou případech správný.
Šlo o reprezentaci v § 72 zákona o DPH od roku 2027 a dohodu o pracovní činnosti v § 5 písm. a) zákona č. 48/1997 Sb.
do roku 2025.

## Rozsah

- Vytáhnout z textu odkaz, jeho umístění a cíl. Rozlišit týž předpis, jiný předpis a záměrný odkaz na dřívější znění.
  Nerozpoznaný tvar vypsat, ne přeskočit.
- Existenci cíle v osnově znění ověřit v Leanu. Python smí odkazy a osnovu jen připravit.
- U citovaných pravidel vypsat odkazy na ustanovení, která model necituje. Ke každému doplnit citaci,
  omezení v [hranicích modelu](../doc/hranice-modelu.md) nebo důvod, proč výpočet neovlivní.
- U téhož pravidla citovaného v různých letech porovnat celé znění a ohlásit ustanovení, které po přečíslování
  upravuje něco jiného. Zkušební porovnání slov vypsalo i záměrné změny, výjimky proto evidovat s důvodem.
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
