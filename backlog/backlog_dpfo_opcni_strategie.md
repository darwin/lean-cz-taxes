# Kombinované opční strategie

[Backlog](../BACKLOG.md) · K posouzení · `backlog_dpfo_opcni_strategie`

[Výpis kontraktů](../doc/kontrakty.md#co-připravit-z-výpisu) přijímá pole `strategie`, ale označenou
pozici vyřadí. Investor potřebuje vidět, co se stane s příjmy, výdaji a daní při různém posouzení
navzájem podmíněných obchodů.

## Rozsah

- Začít dvěma opcemi stejného podkladu a expirace s různými realizačními cenami a opačnými rolemi
  (vertikální spread) v letech 2025–2027. Doložit ID strategie, oba kontrakty, poměr množství,
  způsob vypořádání a poplatky. Vazbu neodvozovat jen ze shody dat.
- Rozlišit skutečné platby za části a souhrnný údaj o čisté prémii. Ověřit, že společný poplatek
  a souhrn nejsou započtené podruhé. Nedoloženou část označit u celé strategie s důvodem.
- Podle [podkladů k mechanismu plnění](../doc/derivaty.md#jak-ověřit-vypořádání) posoudit společné
  a oddělené zacházení. Samotné ID strategie daňové zařazení neurčuje. Přípustné alternativy vést
  v `CzViews` s uvedením opory a [otevřených otázek](../doc/otazky/otazka_dpfo_zdaneni_derivatu.md).

## Ověření

- U vypsaného putu s příjmem 8 000 Kč a koupeného putu s výdajem 3 000 Kč ověřit čistou prémii
  5 000 Kč před poplatky. Přidání souhrnného řádku nesmí tok zdvojnásobit. U každé větve ukázat
  roční úhrny před omezením výdajů i výslednou daň.
- Prověřit expiraci obou částí, přiřazení jedné z nich, chybějící druhou část a různé podklady.
  U samostatných kontraktů bez vazby zachovat dosavadní chování. Rozšíření na dílčí uzávěrky
  naváže na [kontrolu zůstatku](backlog_dpfo_kontrakty_castecne_uzavreni.md).
