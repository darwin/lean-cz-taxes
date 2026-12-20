# Živnost v roce 2028 – odhad odvodů

Orientační odhad roční daně z příjmů a obou pojistných OSVČ za rok 2028.
Rok 2028 model zatím nezná, proto vychází z pravidel roku 2027 a předpokladů uživatele:
průměrná mzda vzroste o 5 %, minimální mzda o 3 %.

Předpoklady: česká rezidence, jen základní sleva na poplatníka, žádné další příjmy, slevy ani odpočty.
Běžná živnost (paušál 60 %) jako hlavní činnost po celý rok, 12 měsíců obou minim.

```dane
verze 1
rok 2028
odhad:
    pravidlaRoku = 2027
    rustPrumerneMzdy = 5
    rustMinimalniMzdy = 3

varianta "Odhad 2028"
    osvc.zivnost = ~900 000            # odhad příjmů z běžné živnosti, paušál 60 %
    osvc.vydaje = pausal
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12

varianta "Tržby 950 000" z "Odhad 2028"
    osvc.zivnost = ~950 000            # alternativní odhad příjmů, ostatní předpoklady stejné
```

## Příště

- Až model dostane skutečné parametry roku 2028, smaž blok `odhad` a výpočet zopakuj.
- Varianta „Tržby 950 000“ dědí vše z „Odhad 2028“ a mění jen `osvc.zivnost`. Odvody vzrostou o 3 000 Kč (jen daň),
  pojistné zůstává na minimech.
- Pokud se změní očekávané příjmy, uprav `osvc.zivnost`. Při potvrzení odstraň `~`.
- Zopakování: `./cz-tax check plan.md --ucel odvody --strict --json` a `./cz-tax run plan.md --ucel odvody --json`, rozdíl variant `./cz-tax diff plan.md --ucel odvody --json`.
