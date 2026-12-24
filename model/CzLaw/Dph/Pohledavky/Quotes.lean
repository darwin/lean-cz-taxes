import CzLaw.Quote
import CzLaw.Dph.Pohledavky.Model

/-! Citace k odpoctu z neuhrazeneho nakupu. -/

namespace CzLaw.Dph.Pohledavky

def quotes : List Quote := [
  ⟨.effectiveBetween "2025-01-01" "2026-12-31" .rule, [``grace, ``lapse, ``Part.unpaid, ``changes, ``share], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_3",
    "(3) Není-li pohledávka ze zdanitelného plnění zcela uspokojena do posledního dne šestého kalendářního měsíce bezprostředně následujícího po kalendářním měsíci, v němž se stala splatnou, je dlužník, který je plátcem, povinen uplatněný odpočet daně snížit ve výši vypočtené z neposkytnuté úplaty, a to za zdaňovací období, do kterého náleží tento poslední den. U plátce, jehož zdaňovacím obdobím je kalendářní čtvrtletí, povinnost snížit uplatněný odpočet daně nevzniká, pokud dojde k úplnému uspokojení pohledávky nejpozději poslední den zdaňovacího období, v němž uplynula lhůta 6 kalendářních měsíců bezprostředně následujících po kalendářním měsíci, v němž se pohledávka stala splatnou."⟩,
  ⟨.effectiveBetween "2025-01-01" "2026-12-31" .rule, [``longGrace], "sb-2004-235_2026-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_3",
    "lhůta 6 kalendářních měsíců"⟩,
  ⟨.effectiveFrom "2027-01-01" .rule, [``grace, ``lapse, ``Part.unpaid, ``changes, ``share], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_3",
    "(3) Není-li pohledávka ze zdanitelného plnění zcela uspokojena do posledního dne třetího kalendářního měsíce bezprostředně následujícího po kalendářním měsíci, v němž se stala splatnou, je dlužník, který je plátcem, povinen uplatněný odpočet daně snížit ve výši vypočtené z neposkytnuté úplaty, a to za zdaňovací období, do kterého náleží tento poslední den. U plátce, jehož zdaňovacím obdobím je kalendářní čtvrtletí, povinnost snížit uplatněný odpočet daně nevzniká, pokud dojde k úplnému uspokojení pohledávky nejpozději poslední den zdaňovacího období, v němž uplynula lhůta 3 kalendářních měsíců bezprostředně následujících po kalendářním měsíci, v němž se pohledávka stala splatnou."⟩,
  ⟨.effectiveFrom "2027-01-01" .rule, [``shortGrace], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_3",
    "lhůta 3 kalendářních měsíců"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``restored, ``share], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_4",
    "(4) Provedl-li dlužník opravu odpočtu daně podle odstavce 3, je dlužník, který je plátcem, oprávněn provést opravu odpočtu daně, která má za následek zvýšení opraveného odpočtu daně, pokud pohledávka ze zdanitelného plnění byla zcela nebo zčásti uspokojena, a to nejdříve za zdaňovací období, ve kterém dojde k tomuto uspokojení pohledávky. Oprava odpočtu daně se provede ve výši vypočtené z poskytnuté úplaty dlužníkem."⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``restoreLimit], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_9",
    "(9) Opravu odpočtu daně podle odstavce 4 lze provést do konce druhého kalendářního roku bezprostředně následujícího po konci zdaňovacího období, ve kterém je dlužník oprávněn provést nejdříve tuto opravu odpočtu daně."⟩,
  ⟨.effectiveFrom "2025-01-01" .input, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_6",
    "(6) Při opravě odpočtu daně podle odstavců 1 až 4 se přihlédne ke všem předchozím opravám odpočtu daně podle odstavců 1 až 4. Pokud byla oprava odpočtu daně podle odstavce 1 nebo 3 provedena ve výši uplatněného odpočtu daně, další oprava odpočtu daně podle odstavce 1 nebo 3 se neprovede."⟩,
  ⟨.effectiveFrom "2025-01-01" .input, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_7",
    "(7) Opravu odpočtu daně podle odstavců 1 až 4 dlužník prokazuje opravným daňovým dokladem nebo jiným způsobem."⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_1",
    "(1) Pokud se dlužník, který je plátcem, dozvěděl nebo dozvědět měl a mohl, že nastaly skutečnosti rozhodné pro provedení opravy základu daně v případě nedobytné pohledávky, změny výše opravy základu daně určené kvalifikovaným odhadem nebo dodatečné opravy základu daně, na základě kterých dojde ke snížení uplatněného odpočtu daně, ve lhůtě pro daný způsob opravy základu daně, je povinen uplatněný odpočet daně snížit, a to za zdaňovací období, ve kterém se o těchto skutečnostech dozvěděl nebo dozvědět měl a mohl."⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_2",
    "(2) Provedl-li dlužník opravu odpočtu daně podle odstavce 1, je dlužník, který je plátcem, oprávněn provést opravu odpočtu daně, pokud nastaly skutečnosti rozhodné pro provedení opravy základu daně v případě nedobytné pohledávky, změny výše opravy základu daně určené kvalifikovaným odhadem, dodatečné opravy základu daně nebo zrušení opravy základu daně, které mají za následek zvýšení opraveného odpočtu daně, a to nejdříve za zdaňovací období, ve kterém"⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_2/pism_a",
    "a) mu byl doručen opravný daňový doklad, nebo"⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_2/pism_b",
    "b) nastaly skutečnosti rozhodné pro provedení opravy základu daně v případě nedobytné pohledávky, změny výše opravy základu daně určené kvalifikovaným odhadem, dodatečné opravy základu daně nebo zrušení opravy základu daně, pokud věřiteli nevznikla povinnost vystavit opravný daňový doklad."⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_5",
    "(5) Opravu odpočtu daně podle odstavce 2 lze provést v případě dodatečné opravy základu daně, která je provedena na základě postoupení pohledávky, pouze do výše základu daně stanoveného z částky, kterou uhradil dlužník postupníkovi."⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``changes], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_10/par_74b/odst_8",
    "(8) Opravu odpočtu daně podle odstavce 2 lze provést do konce druhého kalendářního roku bezprostředně následujícího po konci zdaňovacího období, ve kterém se oprava základu daně, změna výše opravy základu daně, dodatečná oprava základu daně nebo zrušení opravy základu daně považují jako samostatná zdanitelná plnění za uskutečněná."⟩,
  ⟨.rule, [``grace], "sb-2024-461_2025-01-01", "novela/cast_1/cl_2/bod_17",
    "17. Na nárok na odpočet daně, který vznikl přede dnem nabytí účinnosti tohoto zákona, se § 74b zákona č. 235/2004 Sb., ve znění účinném ode dne nabytí účinnosti tohoto zákona, nepoužije."⟩,
  ⟨.rule, [``grace], "sb-2026-180_2027-01-01", "novela/cast_3/par_33/bod_1",
    "1. Pro daňové povinnosti u daně z přidané hodnoty vzniklé přede dnem nabytí účinnosti tohoto zákona, jakož i pro práva a povinnosti s nimi související se použije zákon č. 235/2004 Sb., ve znění účinném přede dnem nabytí účinnosti tohoto zákona."⟩]

end CzLaw.Dph.Pohledavky
