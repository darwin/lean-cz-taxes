import CzLaw.Dph.Registrace.Model

namespace CzLaw.Dph.Registrace

def quotes : List Quote := [
  ⟨.rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2/pism_a",
    "ve včas podané přihlášce k registraci sdělila, že se chce stát plátcem tímto dnem"⟩,
  ⟨.rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2",
    "je plátcem dnem následujícím"⟩,
  ⟨.rule, [``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "od prvního dne kalendářního roku bezprostředně následujícího"⟩,
  ⟨.rule, [``crossings, ``immediateLimit], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_2/pism_b",
    "překročil v příslušném kalendářním roce částku 2 536 500 Kč"⟩,
  ⟨.rule, [``crossings, ``turnoverLimit, ``Registration.starts], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_1/par_6/odst_1",
    "překročil částku 2 000 000 Kč"⟩,
  ⟨.rule, [``crossings], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_1/par_4a/odst_1/pism_a",
    "zdanitelné plnění"⟩,
  ⟨.rule, [``crossings], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_1/par_4a/odst_1",
    "souhrn úplat bez daně, které osobě povinné k dani náleží za uskutečněná plnění s místem plnění v tuzemsku"⟩,
]

end CzLaw.Dph.Registrace
