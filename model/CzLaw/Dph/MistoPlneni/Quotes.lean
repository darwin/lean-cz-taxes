import CzLaw.Dph.MistoPlneni.Model

namespace CzLaw.Dph.MistoPlneni

def quotes : List Quote := [
  ⟨.rule, [``general], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_9/odst_1",
    "(1) Místem plnění při poskytnutí služby osobě povinné k dani, která jedná jako taková, je místo, kde má tato osoba sídlo. Pokud je však tato služba poskytnuta provozovně osoby povinné k dani, nacházející se v jiném místě, než kde je její sídlo, je místem plnění místo, kde je tato provozovna umístěna. Za tuto provozovnu se považuje organizační složka této osoby povinné k dani, která může přijímat a využívat služby, které jsou poskytovány pro potřebu této provozovny, neboť je dostatečně stálá a má vhodné personální a technické zdroje."⟩,
  ⟨.rule, [``general], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_9/odst_2",
    "(2) Místem plnění při poskytnutí služby osobě nepovinné k dani je místo, kde má osoba poskytující službu sídlo. Pokud je však tato služba poskytnuta prostřednictvím provozovny osoby povinné k dani, nacházející se v jiném místě, než kde je její sídlo, je místem plnění místo, kde je tato provozovna umístěna."⟩,
  ⟨.rule, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10/odst_1",
    "(1) Místem plnění při poskytnutí služby vztahující se k nemovité věci, včetně služby znalce, odhadce a realitní kanceláře, služby ubytovací, udělení práv na užívání nemovité věci a služby při přípravě a koordinaci stavebních prací, jako jsou zejména služby architekta a stavebního dozoru, je místo, kde se nemovitá věc nachází."⟩,
  ⟨.excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10/odst_2",
    "(2) Službou vztahující se k nemovité věci se pro účely stanovení místa plnění rozumí služba, která má dostatečnou přímou souvislost s danou nemovitou věcí podle přímo použitelného předpisu Evropské unie, kterým se stanoví prováděcí opatření ke směrnici o společném systému daně z přidané hodnoty7e)."⟩,
  ⟨.rule, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10a/frag_5896281",
    "Místem plnění při poskytnutí služby přepravy osob je místo, kde se příslušný úsek přepravy uskutečňuje."⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``place], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10b/odst_1",
    "(1) Místem plnění při poskytnutí služby v oblasti kultury, umění, sportu, vědy, vzdělávání a zábavy je místo konání kulturní, umělecké, sportovní, vědecké, vzdělávací, zábavní nebo podobné akce, pokud jde o"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10b/odst_1",
    "(1) Místem plnění při poskytnutí služby spočívající v oprávnění ke vstupu na kulturní, uměleckou, sportovní, vědeckou, vzdělávací, zábavní nebo podobnou akci nebo služby přímo související s tímto vstupem osobě povinné k dani je místo, kde se tato akce skutečně koná."⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``place], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10b/odst_1/pism_a",
    "a) službu spočívající v oprávnění ke vstupu na takovou akci, včetně služby přímo související s tímto oprávněním, nebo"⟩,
  ⟨.effectiveFrom "2025-01-01" .excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10b/odst_2",
    "(2) Odstavec 1 se nepoužije na oprávnění ke vstupu na akci v případě virtuální účasti osoby povinné k dani."⟩,
  ⟨.rule, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10c/odst_1",
    "(1) Místem plnění při poskytnutí stravovací služby je místo, kde je tato služba skutečně poskytnuta."⟩,
  ⟨.excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10c/odst_2",
    "(2) Pokud je však poskytnuta stravovací služba na palubě lodi nebo letadla anebo ve vlaku během úseku přepravy osob uskutečněného na území Evropské unie, je místem plnění místo zahájení přepravy osob."⟩,
  ⟨.rule, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10d/odst_1",
    "(1) Místem plnění při poskytnutí krátkodobého nájmu dopravního prostředku je místo, kde osoba, které je služba poskytnuta, dopravní prostředek skutečně fyzicky přebírá. Krátkodobým nájmem dopravního prostředku se pro účely stanovení místa plnění při poskytnutí nájmu dopravního prostředku rozumí nepřetržité držení nebo užívání dopravního prostředku po dobu nepřesahující 30 dní a u lodí nepřesahující 90 dní."⟩,
  ⟨.excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10d/odst_4",
    "(4) Je-li místo plnění při poskytnutí nájmu dopravního prostředku stanoveno podle odstavců 1 až 3"⟩,
  ⟨.excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10d/odst_4/pism_a",
    "a) v tuzemsku a ke skutečnému užití nebo spotřebě dochází ve třetí zemi, za místo plnění se považuje třetí země,"⟩,
  ⟨.excluded, [``place], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_2/dil_2/oddil_2/par_10d/odst_4/pism_b",
    "b) ve třetí zemi a ke skutečnému užití nebo spotřebě dochází v tuzemsku, za místo plnění se považuje tuzemsko."⟩,
  ⟨.effectiveUntil "2024-12-31" .rule, [``inTurnover], "sb-2004-235_2024-01-01", "norma/cast_1/hlava_1/par_4a/odst_1",
    "(1) Obratem se pro účely tohoto zákona rozumí souhrn úplat bez daně, které osobě povinné k dani náleží za uskutečněná plnění s místem plnění v tuzemsku, jde-li o úplaty za"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``inTurnover], "sb-2004-235_2027-01-01", "norma/cast_1/hlava_1/par_4a/odst_1",
    "(1) Obratem v tuzemsku se pro účely daně z přidané hodnoty rozumí souhrn úplat bez daně, které osobě povinné k dani náleží za uskutečněná plnění s místem plnění v tuzemsku, jde-li o úplaty za"⟩]

end CzLaw.Dph.MistoPlneni
