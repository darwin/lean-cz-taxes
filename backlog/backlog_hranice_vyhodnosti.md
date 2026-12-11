# [backlog_hranice_vyhodnosti] Hledání hranic mimo Lean, důkaz v Leanu

- Lean je špatný nástroj na hledání optima a dobrý na dokazování hranic. Model už dokazuje monotonii daně a rozhodných příjmů paušálního režimu (`tax16_mono`, `incomeLimit_mono`) a srovnání s běžným zdaněním pro konkrétní scénáře, obecné hranice výhodnosti ale nehledá.
- Hledat hranice mimo Lean, SMT solverem nebo obyčejným prohledáváním nad funkcí extrahovanou z modelu (`lake exe` nebo export). Nalezenou hranici pak dokázat v Leanu jako větu typu „pro příjem nad X je paušální režim vždy výhodnější než běžné zdanění“ s výčtem předpokladů.
- Ověřit na srovnání paušálního režimu s běžným zdaněním pro živnost s výdaji 60 %: hledání najde hranici, věta ji potvrdí pro všechny příjmy v rozsahu pásma a výstup uvede výklady `-- MODEL:`, o které se věta opírá.
- Zdroj položky je externí revize dvou AI agentů z 11. 12. 2026. Navazuje na `backlog_doklad_vypoctu` a pro víceleté otázky na `backlog_vicelete_obdobi`. Odhad pracnosti je větší. [Věty paušálního režimu](../CzLaw/Zdp/PausalniRezim/Theorems.lean)
