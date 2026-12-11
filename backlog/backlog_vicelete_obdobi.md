# [backlog_vicelete_obdobi] Víc let v jednom modelu, každý se svými citacemi

Rozpracováno na větvi `vicelete-obdobi-2025`. Druhým ročníkem je 2025, pro který jsou dostupné ověřené řádky EPO a ČSSZ.

- Model počítá rok 2026. `LawPeriod` a označení `.ruleFor <rok>` už vážou číselné parametry na ročník a `CzLaw/Zdp/PausalniRezim/Advance.lean` počítá zálohu pro rok 2027. Výpočet, věty i klíč `period` v `sources/manifest.json` ale předpokládají jediné období.
- Daňové plánování je téměř vždy víceleté (kdy vyplatit dividendu, kdy přejít do paušálního režimu, kdy prodat), proto jde o rozhodnutí o architektuře před dalším rozšiřováním. Navrhnout, jak model nese víc období vedle sebe: parametry a pravidla podle roku, manifest znění pro každé období a věty, které platí pro všechna období, v nichž se citované uzly nezměnily. Změněné ustanovení cituje každé období zvlášť.
- Ověřit doplněním roku 2025 nebo 2027 vedle roku 2026. Výsledky roku 2026 se nezmění a věta platná pro oba roky projde kontrolou citací v obou zněních. Rok 2025 lze porovnat s dosavadními záznamy formulářů v `examples/formulare/`.
- Zdroj položky je externí revize dvou AI agentů z 11. 12. 2026. Odhad pracnosti je větší. [Období a manifest](../README.md) · [Ustanovení změněné během období](../AGENTS.md#pravidla)
