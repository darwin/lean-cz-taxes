import CzLaw.Quote

/-!
# CzLaw.ZdravotniPojistne.Osvc.Rate — sazba pro OSVC, zamestnance i OBZP

Sazba zustava pod puvodnim jmenem `Osvc.ratePct`. Zadny z platcu kvuli ni nepotrebuje
vypocet vymerovaciho zakladu ostatnich platcu.
-/

namespace CzLaw.ZdravotniPojistne.Osvc

/-- § 2 odst. 1: pojistne cini 13,5 % z vymerovaciho zakladu. -/
def ratePct : Rat := 13.5

attribute [law_rule] ratePct

end CzLaw.ZdravotniPojistne.Osvc
