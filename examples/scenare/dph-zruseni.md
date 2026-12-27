# Kolik DPH vrátím, když přestanu být plátcem

Truhlářka Malá chce ukončit registraci k DPH, protože teď pracuje hlavně pro domácnosti. Před dvěma lety si koupila
dodávku, letos brusku a v dílně má materiál. Ze všeho si odečetla daň. Jedna faktura za lak ještě čeká na zaplacení.
Jméno, doklady i částky jsou smyšlené.

Kolik daně vrátí, když plátcovství skončí v květnu? A pomůže jí počkat do prosince, až materiál spotřebuje?

```alenka
verze 1
rok 2026

varianta "Zůstane plátcem"
    dph.platceOd = 01.01.2023

    dph.nakupy.dodavka:
        datum = 15.03.2024
        doruceno = 15.03.2024
        ucel = plny
        majetek = ano
        sazba = 21 %
        zaklad = 600 000 Kč
        dan = 126 000 Kč
        zaplaceno = 15.03.2024
        puvodneCtvrtletne = ne
        uplatneni.brezen:
            obdobi = 31.03.2024
            castka = 126 000 Kč
            ctvrtletne = ne

    dph.nakupy.material:
        datum = 10.02.2026
        doruceno = 10.02.2026
        ucel = plny
        sazba = 21 %
        zaklad = 100 000 Kč
        dan = 21 000 Kč
        zaplaceno = 10.02.2026
        uplatneni.unor:
            obdobi = 28.02.2026
            castka = 21 000 Kč

    dph.nakupy.bruska:
        datum = 10.03.2026
        doruceno = 10.03.2026
        ucel = plny
        sazba = 21 %
        zaklad = 20 000 Kč
        dan = 4 200 Kč
        zaplaceno = 10.03.2026
        uplatneni.brezen:
            obdobi = 31.03.2026
            castka = 4 200 Kč

    dph.nakupy.lak:
        datum = 10.04.2026
        doruceno = 10.04.2026
        ucel = plny
        sazba = 21 %
        zaklad = 10 000 Kč
        dan = 2 100 Kč
        uplatneni.duben:
            obdobi = 30.04.2026
            castka = 2 100 Kč

varianta "Skončí v květnu" z "Zůstane plátcem"
    # Den, kdy finanční úřad oznámil rozhodnutí.
    dph.platceDo = 24.05.2026
    dph.nakupy.material.zbyvaKeZruseni = 40 000 Kč
    dph.nakupy.bruska.zbyvaKeZruseni = 20 000 Kč
    dph.nakupy.bruska.vUzivani = ano
    # Faktura je po splatnosti.
    dph.nakupy.lak.dluhKeZruseni = 12 100 Kč

    dph.prodeje.stul:
        druh = zbozi
        datum = 10.09.2026
        cena = 50 000 Kč
        sDani = ne
        sazba = 21 %
        bezDic = ano
        zarazeni = "Stůl na míru"
        puvod = "Smyšlená objednávka"

varianta "Skončí v prosinci" z "Zůstane plátcem"
    dph.platceDo = 15.12.2026
    dph.nakupy.material.zbyvaKeZruseni = 10 000 Kč
    dph.nakupy.bruska.zbyvaKeZruseni = 20 000 Kč
    dph.nakupy.bruska.vUzivani = ano

    dph.prodeje.stul:
        druh = zbozi
        datum = 10.09.2026
        cena = 50 000 Kč
        sDani = ne
        sazba = 21 %
        bezDic = ano
        zarazeni = "Stůl na míru"
        puvod = "Smyšlená objednávka"

varianta "V květnu převede dílnu do s. r. o." z "Zůstane plátcem"
    dph.platceDo = 24.05.2026
    dph.zruseniBezSnizeni = ano
```

```bash
./alenka dph examples/scenare/dph-zruseni.md
```

| Co vrátí v posledním přiznání | Skončí v květnu | Skončí v prosinci | Převede dílnu do s. r. o. |
| --- | ---: | ---: | ---: |
| Dodávka | 75 600 Kč | 75 600 Kč | 0 Kč |
| Materiál, který zbyl | 8 400 Kč | 2 100 Kč | 0 Kč |
| Bruska | 3 150 Kč | 700 Kč | 0 Kč |
| Nezaplacená faktura za lak | 2 100 Kč | 0 Kč | 0 Kč |
| **Celkem** | **89 250 Kč** | **78 400 Kč** | **0 Kč** |

- **Dodávka** vrátí tři pětiny odpočtu za roky 2026, 2027 a 2028. Měsíc konce v roce nerozhoduje, od ledna by ale
  zbývaly už jen dvě pětiny.
- **Materiál** vrátí celou daň z toho, co v dílně zůstalo.
- **Bruska** se počítá po měsících. Čím déle ji plátkyně používá, tím méně vrátí, po roce už nic.
- **Faktura za lak** je v květnu po splatnosti. Kdyby ji do konce registrace zaplatila, daň by nevracela.
- **Převod do s. r. o.** odpočet nevrací, jen když živnostnice vloží do nové společnosti celý obchodní majetek, je jejím
  jediným zakladatelem a společnost v činnosti hned pokračuje.
- **Stůl prodaný v září** už bývalá plátkyně prodá bez daně. Kdo končí až v prosinci, z něj ještě přizná 10 500 Kč.

Jak zrušení registrace zapsat, vysvětluje [návod](../../doc/dph.md#zrušení-registrace).
