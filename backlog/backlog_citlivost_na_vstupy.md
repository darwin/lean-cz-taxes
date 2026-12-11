# [backlog_citlivost_na_vstupy] Na kterých vstupech výsledek visí

- Důkaz ručí za výpočet, ne za vstupy. Chyba se přesouvá do zařazení příjmu, splnění časového testu a podobných skutečností, které model přebírá ze vstupu (citace `.input`). Skoky už model dokazuje (`CzLaw/Zdp/Dpfo/Cliffs.lean`), ale uživatel se z výstupu nedozví, které vstupy jsou pro jeho výsledek kritické.
- Doplnit k variantě přehled citlivosti: o kolik se výsledek změní, když položka vzroste nebo klesne o zadanou částku, když patří k jinému paragrafu (§ 7 místo § 9, § 10 místo § 8) nebo když neplatí podmínka přenesená na vstup. Uvést nejbližší hranici, za kterou výsledek skočí, a ustanovení, které skok způsobí.
- Ověřit na syntetických případech u známých hranic: cenné papíry na 100 000 a 100 001 Kč, časový test a rozhodná částka vedlejší činnosti 117 520 a 117 521 Kč. Přehled musí uvést právě tyto skoky a jejich výši shodně s větami v modelu.
- Zdroj položky je externí revize dvou AI agentů z 11. 12. 2026. Navazuje na `backlog_doklad_vypoctu`. Odhad pracnosti je střední. [Skoky](../doc/vysledky.md#skoky) · [Druhy citací](../AGENTS.md#pravidla)
