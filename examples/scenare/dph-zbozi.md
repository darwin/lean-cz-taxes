# Stroj z Německa, kování z Číny a nábytek za hranice

Mám truhlárnu. V březnu mi přišla fréza z Německa za 8 000 EUR, v dubnu kování z Číny. V květnu jsem poslal stůl
rakouské firmě a v červnu židle zákazníkovi do Švýcarska. Kde zaplatím DPH, co z ní dostanu zpět a co mám kam nahlásit?
Vyplatí se mi být plátcem? Doklady, DIČ i kurz 25 Kč za euro jsou smyšlené.

```alenka
verze 1
rok 2026

varianta Neplátce
    dph.nakupy.freza:
        plneni = zbozi
        dodavatel = registrovanyVEu
        odkud = jinyStatEU
        datum = 10.03.2026
        vystaveno = 20.03.2026
        zaklad = 8 000
        dan = 1 520
        mena = EUR
        kurz = 25
        denKurzu = 10.03.2026
        ucel = plny
        platby.uhrada:
            datum = 20.03.2026
            castka = 9 520
            castkaKc = 238 000 Kč

    dph.nakupy.kovani:
        plneni = zbozi
        dodavatel = ostatniNeusazeny
        odkud = tretiZeme
        datum = 14.04.2026
        zaklad = 40 000 Kč
        celniHodnota = 42 000 Kč
        clo = 2 000 Kč
        vedlejsi = 1 000 Kč
        sazba = 21 %
        ucel = plny
        zaplaceno = 01.04.2026

    dph.prodeje.stul:
        druh = zbozi
        odberatel = registrovanyVEu
        dic = ATU12345678
        kam = jinyStatEU
        prepravaDolozena = ano
        datum = 12.05.2026
        vystaveno = 14.05.2026
        cena = 60 000 Kč

    dph.prodeje.zidle:
        druh = zbozi
        odberatel = mimoEu
        kam = tretiZeme
        vyvezeno = 03.06.2026
        datum = 01.06.2026
        cena = 30 000 Kč

varianta Plátce z Neplátce
    dph.platceOd = 01.01.2024
    dph.nakupy.freza:
        dic = DE123456788
        cisloDokladu = "RE-2026-118"
        odeber dan
        sazba = 21 %
        denKurzu = 20.03.2026
        platby.uhrada:
            castka = 8 000
            castkaKc = 200 000 Kč
        uplatneni.brezen:
            obdobi = 31.03.2026
            castka = 42 000 Kč
    dph.nakupy.kovani.uplatneni.duben:
        obdobi = 30.04.2026
        castka = 9 450 Kč
```

| | Neplátce | Plátce |
| --- | --- | --- |
| Fréza z Německa | Zaplatí i německou daň, celkem 238 000 Kč | Zaplatí 200 000 Kč, řádky 3 a 43 v březnu, 42 000 Kč |
| Kování z Číny | Celní úřad vyměří 9 450 Kč | Řádky 7 a 43 v dubnu, 9 450 Kč |
| Stůl do Rakouska | Nic nehlásí | Řádek 20, hodnota 60 000 Kč, souhrnné hlášení do 25. června |
| Židle do Švýcarska | Nic nehlásí | Řádek 22, hodnota 30 000 Kč |
| Oba nákupy celkem | 289 450 Kč | 242 000 Kč |

Daň z kování se počítá ze 45 000 Kč. K celní hodnotě 42 000 Kč se přičte clo 2 000 Kč a tuzemská doprava 1 000 Kč, i
když dodavateli zaplatím jen 40 000 Kč. Fakturu dopravce příklad vynechává.

Oba prodeje jsou bez české daně, protože mám doklad o přepravě stolu a potvrzení o výstupu židlí z EU. Do obratu
90 000 Kč ale patří u obou variant. Fréza se vejde do ročního limitu 326 000 Kč, proto ji neplátce v Česku nedaní.
[Pravidla pro zboží přes hranice](../../doc/dph.md#zboží-přes-hranice)
