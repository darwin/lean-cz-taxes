# Zaměstnání a vedlejší živnost

Chci znát roční daň a pojistné OSVČ. Používám výdajový paušál.
Mzdu zadávám ročně, takže pojistné zaměstnance se zde nepočítá.
Ověřím podmínky vedlejší činnosti a měsíce, kdy pro mě platí zdravotní minimum.

```alenka
verze 1
rok 2026
varianta "Při zaměstnání"
    zamestnani = ?                     # roční hrubá mzda
    osvc.zivnost = ?
    osvc.vydaje = "pausal"
    pojistne.zdravotniMinimumMesicu = ?  # i známá nula má význam
    pojistne.duchodoveVedlejsiMesicu = ?
```
