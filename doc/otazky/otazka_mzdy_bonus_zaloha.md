# Bonus a samostatná záloha od roku 2027 (§ 35d odst. 5)

[Výkladové otázky](../otazky.md) · Otázka 21 · Otevřeno · `otazka_mzdy_bonus_zaloha`

O vyplacený měsíční bonus plátce [podle § 35d odst. 5](../../sources/esbirka/sb-1992-586/2027-01-01.md#-35d) sníží odvod záloh na daň za příslušný měsíc. Od roku
2027 je zálohou i daň z malých příjmů [podle § 6 odst. 4](../../sources/esbirka/sb-1992-586/2027-01-01.md#-6), dřív to byla srážková daň. [Daňový kalendář](https://financnisprava.gov.cz/cs/danovy-kalendar)
Finanční správy přitom vede odvod těchto záloh jako samostatnou událost ve stejný den (ověřeno 23. 12. 2026).

1. Snižuje bonus úhrn obou záloh? Svědčí pro to společné označení „zálohy na daň“ a to, že § 38ha odst. 4 určuje výši
   zálohy v hlášení jedním úhrnem za všechny poplatníky.
2. Nebo jen běžné zálohy, protože se samostatná záloha odvádí zvlášť? Bonus by se pak déle převáděl do dalších měsíců.

Model používá první čtení. Rozdíl vznikne právě tehdy, když v některém měsíci běžné zálohy na bonusy nestačí a firma
zároveň sráží zálohu z malých příjmů. Podle druhého čtení se převede větší část bonusu, takže se odvod liší i v některém
z dalších měsíců. Úhrn odvodů je pak vyšší přesně o bonus, který se navíc převádí dál. Obojí
[dokazuje Lean](../../model/CzViews/Zdp/Mzdy/BonusRemittance.lean) pro libovolnou řadu měsíců (`equal_iff`,
`total_difference`). Roční daň zaměstnanců ani náklad firmy se nemění. Zbývá doložit postup pokynem Finanční správy.
