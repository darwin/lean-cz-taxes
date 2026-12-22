# Prodej akcií v roce 2026

Otázka: kolik bude roční DPFO, když přijmu nabídku 100 000 Kč za akcie?

```berne
verze 1
rok 2026

zamestnani = 640 000 zdroj "Uživatel, hrubá mzda za rok"

varianta "Bez prodeje"

varianta "Prodej za 100 000" z "Bez prodeje"
    ostatni.cpPrijmy = 100 000 zdroj "Uživatel, nabídka"
    ostatni.cpNaklady = 50 000 zdroj "Uživatel, nákup"

varianta "Prodej za 99 999" z "Prodej za 100 000"
    ostatni.cpPrijmy = 99 999

varianta "Prodej za 100 001" z "Prodej za 100 000"
    ostatni.cpPrijmy = 100 001

varianta "Prodej za 108 800" z "Prodej za 100 000"
    ostatni.cpPrijmy = 108 800

varianta "Prodej za 108 900" z "Prodej za 100 000"
    ostatni.cpPrijmy = 108 900
```

## Výsledek k 22. 12. 2026

| Prodejní cena | Roční DPFO | Daň navíc kvůli prodeji | Z ceny po dani zbude |
| ---: | ---: | ---: | ---: |
| bez prodeje | 65 160 Kč | – | – |
| 99 999 Kč | 65 160 Kč | 0 Kč | 99 999 Kč |
| **100 000 Kč** | **65 160 Kč** | **0 Kč** | **100 000 Kč** |
| 100 001 Kč | 72 660 Kč | 7 500 Kč | 92 501 Kč |
| 108 800 Kč | 73 980 Kč | 8 820 Kč | 99 980 Kč |
| 108 900 Kč | 73 995 Kč | 8 835 Kč | 100 065 Kč |

Příjem do 100 000 Kč včetně je osvobozený podle § 4 odst. 1 písm. t) zákona o daních z příjmů.
Limit platí pro všechny prodeje cenných papírů za rok dohromady. Nad limitem se daní zisk z celého prodeje.

## Potvrzeno uživatelem

- Rok 2026, jediný letošní prodej, krátká držba bez osvobození podle času.
- Nákup za 50 000 Kč, žádné další výdaje, hrubá mzda 640 000 Kč za rok.

## Předpoklady, které uživatel výslovně nepotvrdil

- 100 000 Kč je celá prodejní cena v korunách a peníze přijdou v roce 2026.
- Jde o soukromé akcie mimo obchodní majetek, ne o podíl v s.r.o.
- Česká rezidence, jen základní sleva na poplatníka, žádné jiné příjmy ani odpočty.

## Při příští návštěvě

- Proběhl prodej, za kolik a kdy přišly peníze?
- Přibyl v témže roce jiný prodej cenných papírů?
- Pro doplatek či přeplatek doplnit zálohy sražené zaměstnavatelem.
- Přepočet: `./berne spocitej plan.md --ucel dan --striktni`
