# Rozhodnutí 0044 – Riziková práce a příspěvek na spoření

Datum: 2026-12-24 · Stav: přijato

## Kontext

Model znal jedinou sazbu zaměstnavatele. Za záchranáře a podnikové hasiče se přitom od roku 2023 a za práci ve čtvrté
kategorii od roku 2025 platí vyšší sazba. Od roku 2026 přibyl povinný příspěvek na penzijní spoření za práci ve třetí
kategorii. Obě povinnosti se mohou potkat v jednom měsíci a zákon jejich souběh vylučuje.

## Rozhodnutí

1. Vyšší sazba a příspěvek mají oddělené vstupy `narocnaPrace` a `rizikoveSmeny`. Rozhoduje o nich jiná kategorie práce
   a jiná míra: podíl odpracovaných hodin a počet směn.
2. Zákon č. 324/2025 Sb. má vlastní téma `CzLaw/SporeniNaStari/PovinnyPrispevek`. Souběh se sazbou a daňový dopad
   spojuje modul mezd.
3. Základ se dělí jen v letech, kdy pro danou činnost vyšší sazba platí. Dřív by dvojí zaokrouhlení pojistné zvýšilo.
4. Směny se zadávají délkou a rizikovou částí, ne už započteným počtem. Hranici poloviny směny i osminy počítá model.
5. Příspěvek je nákladem zaměstnavatele za měsíc, ve kterém nárok vznikl, a příjmem zaměstnance v následujícím měsíci,
   kdy se platí. Nezapočítá se do čisté mzdy, protože jeho příjemcem je penzijní společnost.
6. Prosincový příspěvek přejde do ledna polem `zaProsinec`. V řadě let ho doplní nástroje.
7. Nesplněná podmínka není chyba. Výstup uvede důvod a za daný měsíc počítá vyšší sazbu, pokud se na práci vztahuje.

## Zamítnuté alternativy

- Zadání hotové sazby nebo podílu základu by nechalo na uživateli právě to, co se mezi roky a měsíci mění.
- Příspěvek zadaný jako běžná složka `sporeni` by nezkontroloval nárok, nevypnul vyšší sazbu a nezvýšil náklad ve
  správném měsíci.
- Skutečný den platby by vyžadoval i pravidla pro prodlení. Metodika počítá s platbou v měsíci splatnosti.

## Dopady

Do tabulky přibyly oddíly `zvysena sazba` a `prispevek na sporeni`, do odvodů firmy druh `sporeni`. Scénáře bez těchto
údajů počítají totéž co dřív. [Návod](../vstup/prijmy.md#riziková-práce-a-příspěvek-na-spoření) popisuje vstup, [hranice modelu](../hranice-modelu.md#pojistné-zaměstnance) předpoklady.
