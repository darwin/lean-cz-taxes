# Zaměstnání a vedlejší živnost

Chci znát roční daň a pojistné OSVČ. Používám výdajový paušál.
Mzdu zadávám ročně, takže pojistné zaměstnance se zde nepočítá.
Daň proto ověřím přes `--ucel dan` a pojistné OSVČ zvlášť přes `--ucel duchodove` a `--ucel zdravotni`.
Až přidám další variantu se stejnou mzdou, rozdíl v celkových odvodech mi ukáže `porovnej`.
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
