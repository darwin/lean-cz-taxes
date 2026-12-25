import CzLaw.Dph.Registrace.Model

namespace CzLaw.Dph.Registrace

def quotes : List Quote := [
  ⟨.ruleFor 2022, [``crossings, ``Registration.starts], "sb-2022-366_2022-12-03", "novela/cast_1/cl_2/bod_1",
    "1. V případě rozhodného období podle § 6 odst. 1, § 106 odst. 2 písm. b) bodu 1, § 106b odst. 1 písm. a) bodu 1 a § 106b odst. 3 písm. b) zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona, které skončilo přede dnem nabytí účinnosti tohoto zákona, se splnění podmínky podle § 6 odst. 1, § 106 odst. 2 písm. b) bodu 1, § 106b odst. 1 písm. a) bodu 1 a § 106b odst. 3 písm. b) zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona, posuzuje podle zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona."⟩,
  ⟨.ruleFor 2022, [``rollingLimit, ``crossings, ``Registration.starts], "sb-2022-366_2022-12-03", "novela/cast_1/cl_2/bod_2",
    "2. Osoba povinná k dani se dnem 1. ledna 2023 nestane plátcem podle § 6 zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona, a nemá povinnost podat do 15. prosince 2022 přihlášku k registraci podle § 94 odst. 1 zákona č. 235/2004 Sb., ve znění pozdějších předpisů, pokud její obrat podle § 4a zákona č. 235/2004 Sb., ve znění pozdějších předpisů, přesáhl 1 000 000 Kč, ale nepřesáhl 2 000 000 Kč"⟩,
  ⟨.ruleFor 2022, [``rollingLimit, ``crossings, ``Registration.starts], "sb-2022-366_2022-12-03", "novela/cast_1/cl_2/bod_4",
    "4. Osoba povinná k dani se dnem 1. února 2023 nestane plátcem podle § 6 zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona, a nemá povinnost podat do 15 dnů po skončení měsíce prosinec 2022 přihlášku k registraci podle § 94 odst. 1 zákona č. 235/2004 Sb., ve znění pozdějších předpisů, pokud její obrat podle § 4a zákona č. 235/2004 Sb., ve znění pozdějších předpisů, přesáhl 1 000 000 Kč, ale nepřesáhl 2 000 000 Kč"⟩,
  ⟨.effectiveUntil "2022-12-31" .rule, [``crossings, ``formerLimit, ``rollingLimit, ``Registration.starts], "sb-2004-235_2022-07-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "(1) Plátcem se stane osoba povinná k dani se sídlem v tuzemsku, jejíž obrat za nejvýše 12 bezprostředně předcházejících po sobě jdoucích kalendářních měsíců přesáhne 1 000 000 Kč, s výjimkou osoby, která uskutečňuje pouze plnění osvobozená od daně bez nároku na odpočet daně."⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``crossings], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_1/par_4a/odst_1",
    "(1) Obratem se pro účely tohoto zákona rozumí souhrn úplat bez daně, které osobě povinné k dani náleží za uskutečněná plnění s místem plnění v tuzemsku, jde-li o úplaty za"⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``crossings], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_1/par_4a/odst_1/pism_a",
    "a) zdanitelné plnění,"⟩,
  ⟨.effectiveBetween "2023-01-01" "2024-12-31" .rule, [``crossings, ``turnoverLimit, ``Registration.starts], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "(1) Plátcem se stane osoba povinná k dani se sídlem v tuzemsku, jejíž obrat za nejvýše 12 bezprostředně předcházejících po sobě jdoucích kalendářních měsíců přesáhne 2 000 000 Kč, s výjimkou osoby, která uskutečňuje pouze plnění osvobozená od daně bez nároku na odpočet daně."⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``Registration.starts], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2",
    "(2) Osoba povinná k dani uvedená v odstavci 1 je plátcem od prvního dne druhého měsíce následujícího po měsíci, ve kterém překročila stanovený obrat, nestane-li se podle tohoto zákona plátcem dříve."⟩,
  ⟨.rule, [``crossings, ``Registration.starts], "sb-2024-461_2025-01-01", "novela/cast_1/cl_2/bod_4",
    "se splnění podmínek podle § 6 odst. 1 zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona, posuzuje podle zákona č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2/pism_a",
    "ve včas podané přihlášce k registraci sdělila, že se chce stát plátcem tímto dnem"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2",
    "je plátcem dnem následujícím"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "od prvního dne kalendářního roku bezprostředně následujícího"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``crossings, ``immediateLimit], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2/pism_b",
    "překročil v příslušném kalendářním roce částku 2 536 500 Kč"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``crossings, ``turnoverLimit, ``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "překročil částku 2 000 000 Kč"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``crossings], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_1/par_4a/odst_1/pism_a",
    "zdanitelné plnění"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``crossings], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_1/par_4a/odst_1",
    "souhrn úplat bez daně, které osobě povinné k dani náleží za uskutečněná plnění s místem plnění v tuzemsku"⟩,
]

end CzLaw.Dph.Registrace
