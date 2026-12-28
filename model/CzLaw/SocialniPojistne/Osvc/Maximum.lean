import CzLaw.Zdp.Dpfo.Params

/-!
# CzLaw.SocialniPojistne.Osvc.Maximum — rocni strop vymerovaciho zakladu

Vypocet stropu sdileji OSVC a zamestnanci pod puvodnim jmenem `Osvc.maximumBase`.
Uplatneni stropu pri soubehu resi `Osvc.Result.withEmploymentBase`.
-/

namespace CzLaw.SocialniPojistne.Osvc

open CzLaw.Zdp.Dpfo (Params)

/-- § 15a odst. 5: maximalni vymerovaci zaklad je 48nasobek prumerne mzdy. -/
def maximumMultiple : Nat := 48

/-- § 15a odst. 5: maximalni vymerovaci zaklad OSVC. -/
def maximumBase (p : Params) : Int := maximumMultiple * p.averageWage

attribute [law_rule] maximumMultiple maximumBase

end CzLaw.SocialniPojistne.Osvc
