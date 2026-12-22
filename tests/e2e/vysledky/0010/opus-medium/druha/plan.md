# Daň z jediné dohody za rok 2026

Otázka: jaká je celková daň včetně částky mimo přiznání?

Podle sdělení uživatele z 22. 12. 2026 jde o jedinou DPP za leden 2026 u jednoho zaměstnavatele,
10 000 Kč hrubého, bez podepsaného prohlášení poplatníka. Jiné příjmy v roce 2026 nejsou.
Předpokládá se česká rezidence a základní sleva na poplatníka, bez dalších slev a odpočtů.

Výchozí je varianta „Dohoda mimo přiznání“. Druhá varianta slouží jen k porovnání,
uživatel si ji zatím nevybral.

Hypotéza uživatele z 22. 12. 2026: srážku ze všech takových příjmů zahrne do přiznání.
Odpovídá jí varianta „Dohoda v přiznání“, protože lednová dohoda je jediný takový příjem.
Celková daň v ní klesne z 1 500 Kč na 0 Kč.

```berne
verze 1
rok 2026

varianta Dohoda mimo přiznání
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 10000 zdroj "Sdělení uživatele"
          prohlaseni = ne zdroj "Sdělení uživatele"
    zahrnoutSrazkuDpp = ne

varianta Dohoda v přiznání z Dohoda mimo přiznání
    zahrnoutSrazkuDpp = ano
```

## Příště

- Rozhodnout, zda dohodu uvést v přiznání za rok 2026.
- Pokud ano, vyžádat od zaměstnavatele potvrzení o příjmu a sražené dani a ověřit skutečně sraženou částku.
- Skutečnou srážku zatím nedokládá žádný podklad, 1 500 Kč je výsledek výpočtu.

Výpočet zopakuje `./berne spocitej plan.md --ucel dan-celkem --striktni`.
