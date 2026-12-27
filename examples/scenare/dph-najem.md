# Oprava střechy: kolik DPH vrátí stát

Paní Dvořáková je plátce DPH a pronajímá dům. V přízemí má kanceláře účetní firma, která platí nájem s DPH. V patře
jsou ordinace a jejich nájem je od daně osvobozený. Za rok 2026 vyfakturovala 500 000 Kč bez daně za kanceláře a
500 000 Kč za ordinace. Jména, doklady i částky jsou smyšlené.

V červnu nechala opravit střechu za 200 000 Kč a 42 000 Kč DPH. Kolik si z daně odečte? A co když v podkroví, tedy ve
čtvrtině domu, sama bydlí?

```alenka
verze 1
rok 2026

varianta "Kanceláře i ordinace"
    dph.platceOd = 01.01.2023
    dph.zalohovyKoeficient = 60 %

    dph.prodeje.kancelare:
        druh = sluzba
        datum = 31.12.2026
        cena = 500 000 Kč
        sDani = ne
        sazba = 21 %
        zarazeni = "Nájem kanceláří plátci, zvolená daň"
        dic = CZ12345678
        cisloDokladu = 2026001
        puvod = Nájemní smlouva

        platby.najem:
            datum = 31.12.2026
            castka = 605 000 Kč

    dph.prodeje.ordinace:
        druh = sluzba
        datum = 31.12.2026
        cena = 500 000 Kč
        sDani = ne
        rezim = osvobozenoObrat
        zarazeni = Nájem ordinací bez daně
        puvod = Nájemní smlouva

        platby.najem:
            datum = 31.12.2026
            castka = 500 000 Kč

    dph.nakupy.strecha:
        datum = 10.06.2026
        doruceno = 12.06.2026
        ucel = kraceny
        sazba = 21 %
        dic = CZ87654321
        cisloDokladu = 260118
        zaklad = 200 000 Kč
        dan = 42 000 Kč
        zaplaceno = 20.06.2026

        uplatneni.cerven:
            obdobi = 30.06.2026
            castka = 42 000 Kč

    dph.nakupy.malovaniKancelari:
        datum = 15.09.2026
        doruceno = 15.09.2026
        ucel = plny
        sazba = 21 %
        dic = CZ11223344
        cisloDokladu = 0457
        zaklad = 10 000 Kč
        dan = 2 100 Kč
        zaplaceno = 30.09.2026

        uplatneni.zari:
            obdobi = 30.09.2026
            castka = 2 100 Kč

    dph.nakupy.podlahaOrdinace:
        datum = 15.09.2026
        doruceno = 15.09.2026
        ucel = bezNaroku
        sazba = 21 %
        zaklad = 20 000 Kč
        dan = 4 200 Kč
        zaplaceno = 30.09.2026

varianta "Jen kanceláře" z "Kanceláře i ordinace"
    odeber dph.zalohovyKoeficient
    odeber dph.prodeje.ordinace
    odeber dph.nakupy.podlahaOrdinace
    dph.nakupy.strecha.ucel = plny

varianta "Kanceláře a vlastní byt" z "Jen kanceláře"
    dph.nakupy.strecha.pomer = 75 %
    dph.nakupy.strecha.uplatneni.cerven.castka = 31 500 Kč

varianta "Všechno dohromady" z "Kanceláře i ordinace"
    dph.nakupy.strecha.pomer = 75 %
    dph.nakupy.strecha.uplatneni.cerven.castka = 31 500 Kč
```

## Co z toho plyne

| Kdo dům užívá | Odpočet v červnu | Vypořádání v prosinci | Odečteno celkem |
| --- | ---: | ---: | ---: |
| Kanceláře i ordinace | 25 200 Kč | −4 200 Kč | 21 000 Kč |
| Jen kanceláře | 42 000 Kč | – | 42 000 Kč |
| Kanceláře a vlastní byt | 31 500 Kč | – | 31 500 Kč |
| Kanceláře, ordinace a vlastní byt | 18 900 Kč | −3 150 Kč | 15 750 Kč |

- **Střecha slouží všem.** Daň z ní se proto krátí koeficientem. V červnu se použije loňských 60 %. Teprve v prosinci
  je známé, že letos je to 50 %, a rozdíl se vrátí.
- **Vlastní bydlení se odečítá jako první.** Ze 42 000 Kč zůstane 75 %, tedy 31 500 Kč. Koeficient se použije až na
  tento zbytek.
- **Malování kanceláří a podlaha ordinace se nekrátí.** První slouží jen zdaněnému nájmu a odečte se celé. Druhá slouží
  jen osvobozenému nájmu a neodečte se z ní nic.
- Daň, kterou stát nevrátí, zvyšuje cenu opravy. V první variantě zaplatí paní Dvořáková za střechu 221 000 Kč.

Podíl vlastního bytu dokládá scénář, tady plochou. Koeficient počítá model z nájmů celého roku.
[Všechna pravidla a pole](../../doc/dph.md#krácený-a-poměrný-odpočet)
