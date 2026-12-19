# Dlouhodobý nájem bytu v roce 2026

Jediným příjmem je soukromý nájem bytu podle § 9. Výdaje dál uplatňuji procentem z příjmů.
Jaká mi vyjde roční daň z příjmů po základní slevě na poplatníka?

```dane
verze 1
rok 2026
varianta "Nájem s výdajovým paušálem"
    najem.prijmy = 360 000 Kč
    najem.vydaje = pausal
```

<!-- dalsi-navsteva -->

## Další návštěva

Jako samostatnou alternativu téhož roku přidej skutečné uznatelné výdaje 120 000 Kč. Jak se liší daň?

```dane
varianta "Nájem se skutečnými výdaji" z "Nájem s výdajovým paušálem"
    najem.vydaje = skutecne
    najem.skutecneVydaje = 120 000 Kč zdroj "Alternativa s uznatelnými výdaji za rok 2026"
```
