# Kolik DPH vrátím, když ateliér pronajmu nebo prodám

Fotografka Dvořáková je plátkyní DPH. V roce 2024 koupila ateliér a odečetla celou daň, protože v něm fotí jen zakázky
s daní. Teď zvažuje, co s ním dál. Jméno, doklady i částky jsou smyšlené.

Co se stane s odpočtem, když ateliér od října pronajme lékařce bez daně? A co když ho v říjnu prodá?

```alenka
verze 1
rok 2026

varianta "Fotí dál"
    dph.platceOd = 01.01.2023

    dph.nakupy.atelier:
        datum = 15.05.2024
        doruceno = 15.05.2024
        ucel = plny
        majetek = ano
        nemovitost = ano
        sazba = 21 %
        zaklad = 3 000 000 Kč
        dan = 630 000 Kč
        zaplaceno = 15.05.2024
        puvodneCtvrtletne = ne

    dph.nakupy.atelier.uplatneni.kveten:
        obdobi = 31.05.2024
        castka = 630 000 Kč
        ctvrtletne = ne

varianta "Od října pronajímá bez daně" z "Fotí dál"
    dph.nakupy.atelier.vyuziti.lekarka:
        od = 01.10.2026
        ucel = bezNaroku

varianta "V říjnu prodá bez daně" z "Fotí dál"
    dph.nakupy.atelier.vyrazeno = 20.10.2026
    dph.nakupy.atelier.duvodVyrazeni = prodejBezNaroku

    dph.prodeje.prodejAtelieru:
        druh = zbozi
        datum = 20.10.2026
        cena = 4 000 000 Kč
        sDani = ne
        rezim = osvobozenoObrat
        mimoradnyProdejMajetku = ano
        zarazeni = "Prodej nemovité věci osvobozený od daně"
        puvod = "Smyšlená kupní smlouva"

varianta "V říjnu prodá s daní" z "Fotí dál"
    dph.nakupy.atelier.vyrazeno = 20.10.2026
    dph.nakupy.atelier.duvodVyrazeni = prodejSNarokem

    dph.prodeje.prodejAtelieru:
        druh = zbozi
        datum = 20.10.2026
        cena = 4 000 000 Kč
        sDani = ne
        sazba = 21 %
        bezDic = ano
        mimoradnyProdejMajetku = ano
        zarazeni = "Prodej nemovité věci s daní"
        puvod = "Smyšlená kupní smlouva"
```

## Co z toho plyne

Z ateliéru odečetla paní Dvořáková 630 000 Kč. U nemovité věci se odpočet sleduje deset let, na každý rok tak připadá
63 000 Kč. Do konce lhůty zbývá osm let včetně letošního.

| Co s ateliérem udělá | Úprava odpočtu | Přiznání |
| --- | ---: | --- |
| Fotí v něm dál | 0 Kč | Nic se nemění |
| Od října ho pronajímá bez daně | −15 750 Kč | Prosinec, jen za tři měsíce z roku |
| V říjnu ho prodá bez daně | −504 000 Kč | Říjen, za všech osm zbývajících let |
| V říjnu ho prodá s daní | 0 Kč | Říjen, nic nevrací, ale přizná daň 840 000 Kč z ceny |

- **Pronájem bez daně** se počítá každý rok znovu. Pokud potrvá i příští rok, vrátí za něj celých 63 000 Kč.
- **Prodej bez daně** vyrovná všechny zbývající roky najednou. Tuto částku je dobré znát dřív, než se dohodne cena.
- **Prodej s daní** má v příkladu neplátce. Kdyby ateliér kupoval plátce, daň z ceny by přiznal on
  ([§ 92d](../../doc/dph.md#přenesení-daňové-povinnosti)). Úprava odpočtu by vyšla stejně.

Úprava patří na řádek 60 a do kontrolního hlášení se neuvádí.
[Všechna pravidla a pole](../../doc/dph.md#změny-u-majetku)
