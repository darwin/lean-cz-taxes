# [backlog_2024_osvc] Roční DPFO, pojistné OSVČ a paušální režim za rok 2024

Na [společné parametry](../model/CzLaw/Zdp/Dpfo/Params.lean) navázat roční daň rezidenta, slevy,
děti, dary, bydlení a spoření. Ověřit podmínky podání, zálohy, zdravotní minimum a OBZP.

- V [důchodovém pojistném](../model/CzLaw/SocialniPojistne/Osvc/Model.lean) rozlišit běžné minimum,
  zahájení po delší přestávce, vedlejší činnost a souběhy. Prověřit přehled za rok 2023,
  slevu pracujícího důchodce a zproštění záloh. Porovnat výpočet s údaji ČSSZ.
- Provázat všechny tři složky [paušální zálohy](../model/CzLaw/Zdp/PausalniRezim/Advance.lean)
  s ročním výpočtem. Doložit všechna pásma podle
  [Finanční správy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-zakladnim-zmenam-v).
  Znovu dokázat hranici výhodnosti prvního pásma.
- Vyzkoušet skutečné výdaje i procenta, neúspěšný paušální režim a hranice účasti vedlejší OSVČ.
  Porovnat čistý výpočet a případné neověřené korekce.
