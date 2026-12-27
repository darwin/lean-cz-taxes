# Stejný zahraniční software u neplátce a plátce

Za roční licenci od irské společnosti s tamním DIČ platím 10 000 Kč. Fakturu dostanu bez daně
s poznámkou, že ji má přiznat zákazník. Kolik mě software stojí, když nejsem plátce DPH, a co se
změní po registraci? Doklad i platby v tomto příběhu jsou smyšlené.

```alenka
verze 1
rok 2026

varianta Neplátce
    dph.nakupy.licence:
        dodavatel = registrovanyVEu
        plneni = sluzbaPodleOdberatele
        datum = 12.05.2026
        zaklad = 10 000 Kč
        sazba = 21 %
        ucel = plny
        zaplaceno = 20.05.2026

    dph.vyporadani.kveten:
        obdobi = 31.05.2026
        datum = 25.06.2026
        odvod = 2 100 Kč

varianta Plátce z Neplátce
    dph.platceOd = 01.01.2024
    dph.nakupy.licence.uplatneni.kveten:
        obdobi = 31.05.2026
        castka = 2 100 Kč
    odeber dph.vyporadani.kveten
```

Neplátce se prvním takovým nákupem stane identifikovanou osobou. Přihlášku podá do 27. května,
přiznání za květen do 25. června a daň 2 100 Kč zaplatí bez odpočtu. Licence ho stojí 12 100 Kč.
Plátce v květnovém přiznání stejnou daň přizná i odečte. Zaplatí jen 10 000 Kč dodavateli.
Další měsíce bez zahraničního nákupu už identifikovaná osoba nic nepodává, plátce ano.
[Odkud se tyto dny berou](../../doc/dph.md#služby-ze-zahraničí)
