# Náměty a rešerše

[Dokumentace](../README.md) · [Rozvoj modelu](../rozvoj.md)

Když se k nápadu po čase vrátíme, chceme vědět, koho se problém týkal, zda stále trvá
a co už jsme vyzkoušeli. Proto tu spolu s návrhy uchováváme jejich motivaci, zdroje a výsledky pokusů.
Zápis neslibuje realizaci ani neurčuje pořadí práce.

| Zapsáno | Námět | Motivace | Dosavadní zjištění |
| --- | --- | --- | --- |
| 20. 12. 2026 | [Studijní materiály z daňového modelu](studijni-materialy.md) | Student potřebuje poznat, kdy se při změně zadání změní i postup, a ověřit si vlastní zdůvodnění. | U registrace k DPH jsme ověřili shodu stromu s výpočtem a vyzkoušeli samostatné hodnocení výsledku a důvodu. |
| 20. 12. 2026 | [Daňové scénáře v prohlížeči (WASM Explorer)](wasm-explorer.md) | Chceme si bez instalace vyzkoušet různé varianty a probrat je s kolegy nebo daňovým poradcem nad stejným příkladem. | Prototyp v místní větvi `wasm`, která není na GitHubu, přepočítá tři varianty živnosti i bez sítě. Kolem hranice prvního pásma vyšly stejné částky jako v `dpfo`. |
| 26. 12. 2026 | [Oponentura publikací a jejich převod mezi roky](oponentura-publikaci.md) | Autor i čtenář potřebují vědět, která místa v knize nebo metodice neodpovídají zákonu pro daný rok. | U učebnice z roku 2026 dva modely posoudily 78 tvrzení, 16 z nich odporuje zákonu. Odborník nálezy zatím neposoudil. |
| 26. 12. 2026 | [Proč to účetní vyšlo jinak](pricina-rozdilu.md) | Kdo má dva různé výsledky, potřebuje vědět, který údaj nebo pravidlo je rozdělilo a na co se zeptat. | V pokusu s dvanácti chybami v zadání určila samotná daň příčinu jen někdy. S jedním mezisoučtem navíc ji určila vždy. |
| 26. 12. 2026 | [Kdy uplatnit daňovou ztrátu](kdy-uplatnit-ztratu.md) | Živnostník se rozhoduje, kolik dřívější ztráty vyčerpat letos a kolik si ponechat na další roky. | Ve dvou dílnách vyšel lépe odklad. Po zvýšení tržeb v prvním ziskovém roce se pořadí obrátilo. |
| 26. 12. 2026 | [Co lze rozhodnout bez potvrzení z banky](nezname-udaje.md) | Při prodeji akcií chce zaměstnanec vědět, zda na přesné výši úroků z hypotéky záleží. | Ze 101 částek změnila rozdíl daně jediná. Pořadí nabídek zůstalo stejné. Lean ověřil, kdy výjimka při zaokrouhlení nastane. |
| 26. 12. 2026 | [Jak ukázat daňový problém bez vlastních údajů](sdileni-prikladu.md) | Investor se chce na překvapivý výsledek zeptat veřejně a rodinné finance si ponechat pro sebe. | Problém jsme zopakovali s jinými částkami bez dětí a hypotéky. Bez mzdy by rozdíl v dani zmizel. |
| 26. 12. 2026 | [Zátěžová zkouška návrhu zákona](zkouska-navrhu-zakona.md) | Autor novely chce prověřit slib, že si žádný zaměstnanec ve vybrané skupině nepohorší. | Pro smyšlenou změnu slevy a sazby jsme v Leanu dokázali, od které mzdy daň vzroste a o kolik nejvýše. |
| 30. 12. 2026 | [Alenka v Claude Cowork bez místní instalace](claude-cowork.md) | Živnostník chce v novém rozhovoru přidat zakázku k uloženému plánu bez práce s terminálem. | Pro porovnání variant živnosti stačil roční výpočet bez textů předpisů. Spuštění [přenositelného modelu](wasm-explorer.md#distribuce-výpočetního-modelu) v Coworku zbývá ověřit. |

## Jak přidat námět

**Každý námět začněte motivací.** Popište konkrétní situaci. Kdo se v ní ocitá, čeho chce dosáhnout
a co mu v tom dnes brání? Podle čeho pozná, že mu řešení pomohlo? Pak vysvětlete, jak by mohl pomoci model.

Pro krátký nápad stačí řádek v přehledu. Delší rešerši dejte do souboru podle tématu,
například `studijni-materialy.md`. Za úvodní oddíl **Motivace** přidejte návrh, zdroje,
výsledky dosavadních pokusů a otevřené otázky.

Když z námětu vznikne konkrétní zadání, odkažte z [backlogu](../../BACKLOG.md) na původní rešerši.
Ta tu zůstane i po dokončení práce. Přijatá [rozhodnutí o modelu a nástrojích](../rozhodnuti/README.md)
mají vlastní přehled.
