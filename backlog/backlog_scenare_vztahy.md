# [backlog_scenare_vztahy] Členové domácnosti, střídání rodičů a více úvěrů

Model dnes počítá daň dvou dospělých v jedné domácnosti jako u [Novákových](../examples/scenare/spolecne/novakovi.md).
Pro každé dítě volí jednoho rodiče na všechny zadané měsíce. Sdílet mohou jeden úvěr na bytovou potřebu od roku 2021.

- Rozlišit členství v domácnosti, vlastní výpočet a oprávnění k nároku. Umožnit více domácností
  a změny členství. Při změně složení označit nesrovnatelné součty.
- U [zvýhodnění na dítě](../doc/vstup/rodina.md#měsíce-nároku) zadat rodiče po měsících. U slevy na manžela
  rozlišit doložené podmínky a údaje odvozené z plánu. Spolupráci podle
  [§ 13 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-13) přiřadit dvěma existujícím ID.
- Rozlišit [úvěry na bydlení](../doc/vstup/rodina.md#úroky-z-úvěrů-na-bydlení) podle smlouvy,
  účastníků a data obstarání bytové potřeby. Ověřit společný limit při souběhu staršího a novějšího úvěru.
- V [testech propojení](../tools/test_linked.py) zachovat všech 18 rozdělení u Novákových.
  Vyzkoušet předání nároku v červenci, odmítnout překryv jednoho měsíce a započítat každého manžela jen jednou.
