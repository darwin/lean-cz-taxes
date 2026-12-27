# Kontrolní hlášení čtvrtletního plátce

Studio s.r.o. podává přiznání k DPH za čtvrtletí, kontrolní hlášení ale za každý měsíc. V dubnu přijalo zálohu na web,
v květnu ho předalo. Notebook koupilo koncem dubna, doklad k němu dorazil až v květnu. V červnu našlo ve faktuře
za školení chybnou sazbu. Firmy, čísla dokladů i částky jsou smyšlené.

Která hlášení studio podá a co v nich bude? A co se změní, kdyby stejné doklady měl živnostník?

```alenka
verze 1
rok 2026

varianta Studio s.r.o.
    dph.platceOd = 01.01.2024
    dph.ctvrtletne = ano
    dph.pokracovani = ano
    dph.minulyObrat = 1 800 000 Kč
    dph.pravnickaOsoba = ano

    dph.prodeje.web:
        druh = sluzba
        datum = 20.05.2026
        cena = 60 500 Kč
        sDani = ano
        sazba = 21 %
        zarazeni = Tvorba webu
        puvod = Smlouva o dílo
        dic = CZ12345678
        cisloDokladu = 2026002

        platby.zaloha:
            datum = 15.04.2026
            castka = 10 000 Kč
            urcite = ano
            cisloDokladu = 2026001

    dph.prodeje.skoleni:
        druh = sluzba
        datum = 11.05.2026
        cena = 20 000 Kč
        sDani = ne
        sazba = 12 %
        zarazeni = Školení
        puvod = Objednávka
        dic = CZ87654321
        cisloDokladu = 2026003

    dph.prodeje.logo:
        druh = sluzba
        datum = 25.05.2026
        cena = 15 000 Kč
        sDani = ne
        sazba = 21 %
        zarazeni = Návrh loga
        puvod = Objednávka od spolku
        bezDic = ano

    dph.nakupy.notebook:
        datum = 29.04.2026
        doruceno = 06.05.2026
        ucel = plny
        sazba = 21 %
        zaklad = 30 000 Kč
        dan = 6 300 Kč
        dic = CZ11223344
        cisloDokladu = 0004711

        uplatneni.kveten:
            obdobi = 31.05.2026
            castka = 6 300 Kč

    dph.nakupy.papir:
        datum = 12.05.2026
        doruceno = 12.05.2026
        ucel = plny
        sazba = 21 %
        zaklad = 1 000 Kč
        dan = 210 Kč

        uplatneni.kveten:
            obdobi = 31.05.2026
            castka = 210 Kč

    dph.opravy.sazba:
        puvodni = skoleni
        duvod = chyba
        datum = 29.06.2026
        vystaveno = 29.06.2026
        usili = 29.06.2026
        zjisteno = 29.06.2026
        doruceno = 30.06.2026
        spravnaSazba = 21 %
        cisloDokladu = 2026004

varianta Živnostník z Studio s.r.o.
    dph.pravnickaOsoba = ne
```

## Co z toho plyne

- Studio podá hlášení za duben a za květen, živnostník jedno za celé čtvrtletí. Přiznání mají oba stejné.
- Záloha má vlastní doklad přesně za 10 000 Kč, a patří proto mezi doklady uvedené souhrnně (A.5).
  Zbytek ceny je na jiném dokladu a má samostatný řádek (A.4).
- Logo stojí přes 10 000 Kč. Spolek ale DIČ nemá, a doklad tak zůstane v souhrnu.
- Odpočet z notebooku patří do května, kdy doklad dorazil. V řádku zůstává dubnové datum dodavatele.
- Chybnou sazbu našlo studio až po lhůtě pro květnové hlášení. Do pěti pracovních dnů podá následné hlášení se všemi
  květnovými doklady, ve kterém opravený řádek nahradí původní. Živnostník lhůtu ještě má, a stačí mu řádné hlášení.
