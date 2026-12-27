# Oprava domu: kdo odvede DPH

Stavby s.r.o. opravily Domu s.r.o. fasádu a střechu za 200 000 Kč bez daně. Obě firmy jsou plátci a u stavebních
prací mezi plátci přiznává daň odběratel. Na faktuře je proto jen cena bez daně a poznámka „daň odvede zákazník“.
Firmy, čísla dokladů i částky jsou smyšlené.

Kolik oprava stojí, když Dům pronajímá kanceláře firmám s DPH? Kolik, když jsou v domě ordinace a nájem je od daně
osvobozený? A co když Dům vůbec není plátce?

```alenka
verze 1
rok 2026

firma stavby "Stavby"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 500 000 Kč
    dph.platceOd = 01.01.2023
    dph.vazby.oprava = "dum"
    dph.zahrnuto = ne

    dph.prodeje.oprava:
        druh = dilo
        datum = 12.06.2026
        cena = 200 000 Kč
        sDani = ne
        sazba = 21 %
        zarazeni = "Oprava fasády a střechy, CZ-CPA 43"
        puvod = Smlouva o dílo
        cisloDokladu = 2026015
        preneseni = stavebniPrace
        odberatelPlatce = ano
        ekonomickaCinnost = ano
        dic = CZ87654321

        platby.uhrada:
            datum = 30.06.2026
            castka = 200 000 Kč

firma dum "Dům"
    starsiZisk = 0 Kč
    vyplataZisku = 0 Kč
    vysledekPredMzdou = 900 000 Kč
    dph.platceOd = 01.01.2023
    dph.vazby.oprava = "stavby"
    dph.zahrnuto = ne

    dph.nakupy.oprava:
        datum = 12.06.2026
        doruceno = 15.06.2026
        zaklad = 200 000 Kč
        sazba = 21 %
        ucel = plny
        cisloDokladu = 2026015
        preneseni = stavebniPrace
        dodavatelPlatce = ano
        ekonomickaCinnost = ano
        dic = CZ12345678
        zaplaceno = 30.06.2026

varianta Kanceláře s DPH
    dum.dph.nakupy.oprava.uplatneni.cerven:
        obdobi = 30.06.2026
        castka = 42 000 Kč

varianta Ordinace bez DPH z Kanceláře s DPH
    odeber dum.dph.nakupy.oprava.uplatneni
    dum.dph.nakupy.oprava.ucel = bezNaroku
    dum.dph.vyporadani.cerven:
        obdobi = 30.06.2026
        datum = 27.07.2026
        odvod = 42 000 Kč

varianta Dům není plátce z Kanceláře s DPH
    odeber dum.dph.nakupy.oprava.uplatneni
    odeber dum.dph.platceOd
    dum.dph.nakupy.oprava.ucel = bezNaroku
    dum.dph.nakupy.oprava.dan = 42 000 Kč
    odeber stavby.dph.prodeje.oprava.dic
    stavby.dph.prodeje.oprava.bezDic = ano
    stavby.dph.prodeje.oprava.odberatelPlatce = ne
    stavby.dph.prodeje.oprava.platby.uhrada.castka = 242 000 Kč
    stavby.dph.vyporadani.cerven:
        obdobi = 30.06.2026
        datum = 27.07.2026
        odvod = 42 000 Kč
```

## Co z toho plyne

- **Kanceláře s DPH.** Dům daň 42 000 Kč v červnovém přiznání přizná na řádku 10 a zároveň odečte na řádku 43. Úřadu
  nic neplatí a oprava ho stojí 200 000 Kč.
- **Ordinace bez DPH.** Dům daň přizná stejně, odečíst ji ale nesmí. Do 27. července ji zaplatí a oprava ho stojí
  242 000 Kč. S touto platbou je potřeba počítat, protože na faktuře není.
- **Dům není plátce.** Daň účtují Stavby na řádku 1. Dům zaplatí 242 000 Kč rovnou jim.
- Stavby si v každé variantě nechají 200 000 Kč. Mezi plátci uvedou jen hodnotu na řádku 25 a v části A.1 kontrolního
  hlášení. Dům tutéž fakturu uvede v části B.1 se stejným číslem, dnem a kódem 4.
- Druh prací, plátcovství druhé strany a použití pro podnikání dokládá scénář. Zda se přenesení použije, rozhodne
  výpočet. [Všechna pravidla a pole](../../doc/dph.md#přenesení-daňové-povinnosti)
