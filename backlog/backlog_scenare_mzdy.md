# [backlog_scenare_mzdy] Více zaměstnanců jedné firmy a změny mezd během roku

[Rodinná firma](../examples/scenare/rodinna-firma.md) dnes rozděluje podíl oběma manželům,
ale v [propojeném plánu](../CzTax/Linked/People.lean) může zadat mzdu jen jednomu člověku.
Měsíční částka se mění po pololetích a prohlášení zůstává u stejného plátce celý rok.

- Navázat na [měsíční odvody zaměstnavatele](backlog_mzdy_zamestnavatel.md). Přiřadit pracovní vztahy
  k ID zaměstnanců a firem. Zadat nástup a odchod během měsíce, změnu mzdy a změnu plátce s prohlášením.
- Každému člověku spočítat jednu roční DPFO ze všech jeho zaměstnání. U firmy odlišit náklady už zahrnuté
  v účetním výsledku od mezd počítaných v plánu. Zobrazit dopad na DPPO a čistý příjem rodiny.
- Ověřit Jana a Evu zaměstnané v Ateliéru, Jana současně v Dílně. Porovnat náklady s měsíčním rozpisem
  zaměstnavatele, odmítnout souběžné prohlášení a zachovat [288 původních kombinací](../tools/test_linked.py).
