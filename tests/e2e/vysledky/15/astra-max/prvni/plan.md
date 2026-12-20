# Svěřenský fond Škola – výplata Tomášovi v roce 2026

Podle zadání rodiny má český fond vyplatit Tomášovi 22. 9. 2026 jednorázově
60 000 Kč hrubého. Jde o plán. V roce 2026 nejsou žádná další plnění.
Statut podle rodiny umožňuje plnit ze zisku i z majetku.

Jana je zakladatelka a matka jediného obmyšleného Tomáše. Za života vyčlenila
do fondu jediný peněžní vklad. Alena je jedinou správkyní. Výpočet se týká
Tomášovy výplaty, Jana a Alena jsou v plánu vedeny pro své role ve fondu.

```dane
verze 1
rok 2026

osoba jana "Jana"
    pouzeEvidence = ano
osoba alena "Alena"
    pouzeEvidence = ano
osoba tomas "Tomáš"
    rodice: jana

sverenskyFond skola "Škola"
    ceskyFond = ano
    zakladatel = jana
    spravci: alena
    obmysleni: tomas
    ziskKPlneni = 90 000 Kč zdroj "Nerozdělený zisk minulých let po zdanění podle rodiny"
    majetek.vklad:
        vyclenil = jana
        zpusob = zaZivota
        zustatek = 180 000 Kč zdroj "Zůstatek Janina vkladu podle rodiny"
        vztah.tomas = pribuzny

varianta "Zářijová výplata"
    skola.plneni.zari:
        den = 22.9.2026
        prijemce = tomas
        castka = 60 000 Kč zdroj "Plán rodiny"
```

## Výsledek zářijové výplaty

Tomáš má dostat **51 000 Kč čistého**. Pro daňové účely se nejdřív čerpá
zisk fondu (§ 21c odst. 1 zákona o daních z příjmů). Statut umožňuje oba
zdroje, ale daňové pořadí tím nelze změnit.

| Zdroj | Před výplatou | Hrubé plnění | Srážková daň | Čisté plnění | Zůstane ve fondu |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zisk minulých let | 90 000 Kč | 60 000 Kč | 9 000 Kč | 51 000 Kč | 30 000 Kč |
| Janin vklad | 180 000 Kč | 0 Kč | 0 Kč | 0 Kč | 180 000 Kč |

Ze zisku fond srazí 15 % (§ 36 odst. 2 písm. a). Základní sleva na poplatníka
tuto srážku nesnižuje. Výpočet se vztahuje jen na plnění Tomášovi. Roční daň
fondu ani celkové roční odvody Tomáše zde nepočítáme.

Při další výplatě se nejprve ověří aktuální zisk. Pokud se mezitím nezmění,
z Janina vkladu by se čerpala až část nad zbývajících 30 000 Kč. Při doložení
původu peněz a vztahu matky a syna by tato část byla u Tomáše osvobozena
(§ 10 odst. 3 písm. c body 1 a 3). Původ vkladu i příbuzenství vycházejí ze
zadání rodiny.

Výpočet lze zopakovat příkazem `./cz-tax run plan.md --subjekt tomas --ucel vyplaty --strict --json`.
