# Kolik DPH vrátí stát z nákupů před registrací

Truhlář Kučera zatím není plátce DPH a chce se dobrovolně zaregistrovat. V dílně má materiál, novou pilu a loni
dokončenou přestavbu. Všechno zaplatil i s daní, kterou si jako neplátce nemohl odečíst. Jméno, doklady i částky jsou
smyšlené.

Kolik daně dostane zpět, když se stane plátcem od března? A co když si registraci nechá na červenec?

```alenka
verze 1
rok 2026

varianta "Plátce od března"
    dph.platceOd = 01.03.2026

    dph.nakupy.drevo:
        datum = 20.04.2025
        doruceno = 20.04.2025
        ucel = plny
        sazba = 21 %
        zaklad = 100 000 Kč
        dan = 21 000 Kč
        zaplaceno = 20.04.2025
        # Zbytek už je ve prodaném nábytku.
        zbyvaKRegistraci = 40 000 Kč

    dph.nakupy.pila:
        datum = 10.06.2025
        doruceno = 10.06.2025
        ucel = plny
        majetek = ano
        sazba = 21 %
        zaklad = 300 000 Kč
        dan = 63 000 Kč
        zaplaceno = 10.06.2025
        zbyvaKRegistraci = 300 000 Kč

    dph.nakupy.prestavbaDilny:
        datum = 15.05.2024
        doruceno = 15.05.2024
        ucel = plny
        majetek = ano
        nemovitost = ano
        uvedenoDoUzivani = 01.10.2025
        sazba = 21 %
        zaklad = 200 000 Kč
        dan = 42 000 Kč
        zaplaceno = 20.05.2024
        zbyvaKRegistraci = 200 000 Kč

varianta "Plátce od července" z "Plátce od března"
    dph.platceOd = 01.07.2026
```

## Co z toho plyne

| Nákup | Zaplacená daň | Registrace od března | Registrace od července |
| --- | ---: | ---: | ---: |
| Dřevo, zbývá 40 % | 21 000 Kč | 8 400 Kč | 0 Kč |
| Pila | 63 000 Kč | 50 400 Kč | 0 Kč |
| Přestavba dílny | 42 000 Kč | 37 800 Kč | 37 800 Kč |
| **Celkem** | **126 000 Kč** | **96 600 Kč** | **37 800 Kč** |

- **Dřevo.** Odečte se daň z toho, co ke dni registrace leží ve skladu. Nákup ale nesmí být starší než dvanáct měsíců.
- **Pila** slouží déle, a proto se její daň rozkládá na pět let. Rok 2025 už uplynul, zbývají čtyři pětiny.
- **Přestavba dílny** se rozkládá na deset let. Doklad z roku 2024 nevadí, protože dílna začala sloužit až v říjnu
  2025, tedy v posledních dvanácti měsících před registrací.
- **Čekání do července** stojí pana Kučeru 58 800 Kč. Dřevo i pila mezitím dvanáctiměsíční lhůtu překročí.

Celou částku uvede v prvním přiznání na řádku 45. Později už ji uplatnit nejde.
[Všechna pravidla a pole](../../doc/dph.md#nákupy-před-registrací)
