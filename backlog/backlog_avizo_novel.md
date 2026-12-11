# [backlog_avizo_novel] Avízo o novele, která mění výsledek scénáře

- Obecných přehledů novel je dost. Chybí avízo, které se ozve jen tehdy, když navržená změna zákona mění výsledek konkrétního scénáře, s rozdílem v korunách a paragrafem, který ho způsobil. Hlídač sněmovních tisků s API a RSS nabízí například [Co se peče](https://cosepece.cz).
- Doplnit vrstvu „návrh“: znění upravené podle sněmovního tisku nebo pozměňovacího návrhu, které build neověřuje proti e-Sbírce stejně přísně jako vyhlášená znění, protože vyhlášené ještě není. Tisk, který mění zákony č. 586/1992, 589/1992, 592/1992 nebo 155/1995 Sb., spustí přepočet scénáře podle navrženého znění a porovnání s platným.
- Ověřit na syntetických referenčních profilech a na již vyhlášené novele zpětně: profil, kterého se změna týká, dostane rozdíl a paragraf, ostatní nic. Skutečné scénáře drží uživatel mimo repo a nástroji je předává cestou, stejně jako u `lake exe dpfo`.
- Zdroj položky je externí revize dvou AI agentů z 11. 12. 2026. Navazuje na `backlog_vicelete_obdobi` a `backlog_doklad_vypoctu`. Odhad pracnosti je větší. [Žádná osobní data v repu](../AGENTS.md#pravidla)
