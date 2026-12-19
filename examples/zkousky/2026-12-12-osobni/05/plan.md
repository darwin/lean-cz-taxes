# Daň z nájmu za rok 2026

Jediným příjmem je dlouhodobý nájem soukromého bytu podle § 9.
Způsob uplatnění výdajů se mezi roky nemění. Počítám roční daň
se základní slevou na poplatníka, provozní platby neřeším.

```dane
verze 1
rok 2026
varianta "Nájem s výdaji procentem"
    najem.prijmy = 360 000
    najem.vydaje = "pausal"
```

<!-- dalsi-navsteva -->

## Alternativa pro stejný rok se skutečnými výdaji

Při stejném nájemném zvažuji skutečné uznatelné výdaje 120 000 Kč.
Oba postupy porovnávám samostatně za rok 2026.

```dane
varianta "Nájem se skutečnými výdaji" z "Nájem s výdaji procentem"
    najem.vydaje = "skutecne"
    najem.skutecneVydaje = 120 000 Kč
```
