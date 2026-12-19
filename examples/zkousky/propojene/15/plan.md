# Tomášova výplata z fondu Škola v roce 2026

Jana založila český svěřenský fond pro syna Tomáše. Podle statutu mu může správkyně Alena vyplácet
zisk i peníze, které do fondu vložila Jana. Fond má po zdanění nerozdělený zisk z minulých let.
Zářijová výplata je letos jediná.

Kolik Tomáš dostane čistého? Jaká část pochází ze zisku a kolik se vrací z Janina vkladu?

```dane
verze 1
rok 2026

osoba jana Jana
osoba tomas Tomáš
    rodice = ["jana"]
osoba alena Alena
    pouzeEvidence = ano

sverenskyFond skola Škola
    ceskyFond = ano
    zakladatel = jana
    spravci = ["alena"]
    obmysleni = ["tomas"]
    ziskKPlneni = 90 000 Kč
    majetek.vklad:
        vyclenil = jana
        zpusob = zaZivota
        zustatek = 180 000 Kč

varianta "Zářijová výplata"
    skola.plneni.zari:
        den = 22.9.2026
        prijemce = tomas
        castka = 60 000 Kč
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej variantu, kdy tutéž zářijovou platbu zvýšíme na 150 000 Kč. Kolik bude ze zisku a kolik z vkladu, kolik
činí srážka, co zbude ve fondu a kolik navíc dostane syn?

```dane
varianta "Vyšší výplata" z "Zářijová výplata"
    skola.plneni.zari.castka = 150 000 Kč
```
