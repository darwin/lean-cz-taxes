# Tři služby pro rakouskou firmu

Rakouské firmě s tamním DIČ jsem v květnu dodal konzultaci za 2 000 EUR, dohled na stavbě jejího domu
ve Vídni za 30 000 Kč a projekt úpravy jejího pražského bytu za 40 000 Kč. Zákazník je pořád stejný.
Která práce se počítá do obratu pro DPH, kde účtuji českou daň a co mám kam nahlásit? Doklady, DIČ
i kurz 25 Kč za euro jsou smyšlené.

```alenka
verze 1
rok 2026

varianta Neplátce
    dph.prodeje.konzultace:
        druh = sluzba
        odberatel = registrovanyVEu
        dic = ATU12345678
        plneni = sluzbaPodleOdberatele
        datum = 12.05.2026
        cena = 2 000
        mena = EUR
        kurz = 25
        denKurzu = 12.05.2026
        platby.uhrada:
            datum = 01.06.2026
            castka = 2 000
            castkaKc = 49 800 Kč

    dph.prodeje.dohled:
        druh = sluzba
        odberatel = registrovanyVEu
        plneni = nemovitost
        misto = jinyStatEU
        datum = 20.05.2026
        cena = 30 000 Kč

    dph.prodeje.projekt:
        druh = sluzba
        odberatel = registrovanyVEu
        plneni = nemovitost
        misto = tuzemsko
        datum = 28.05.2026
        cena = 40 000 Kč
        sDani = ne
        sazba = 21 %
        zarazeni = "Projektové práce, základní sazba"
        puvod = "Smlouva o dílo"

varianta Plátce z Neplátce
    dph.platceOd = 01.01.2024
```

| | Konzultace | Dohled ve Vídni | Projekt v Praze |
| --- | --- | --- | --- |
| Místo plnění | Rakousko podle zákazníka | Rakousko podle nemovitosti | Česko podle nemovitosti |
| Obrat neplátce | 0 Kč | 0 Kč | 40 000 Kč |
| Přiznání plátce | Řádek 21, hodnota 50 000 Kč | Řádek 26, hodnota 30 000 Kč | Řádek 1, daň 8 400 Kč |
| Souhrnné hlášení | 50 000 Kč do 25. června | Nepatří | Nepatří |

Neplátce se konzultací stane 12. května identifikovanou osobou. Přihlášku podá do 27. května a za květen
jen souhrnné hlášení, protože žádnou daň nepřiznává. Plátce podá přiznání i hlášení.
U dohledu si oba ověří registraci a daň v Rakousku, tu evidence nepočítá. Kurz platby nerozhoduje
o hodnotě v přiznání. Do příjmů daňové evidence jde skutečně přijatých 49 800 Kč.
[Pravidla pro služby do zahraničí](../../doc/dph.md#služby-do-zahraničí)
