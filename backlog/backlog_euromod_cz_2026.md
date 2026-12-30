# Hrubé srovnání s modelem EUROMOD

[Backlog](../BACKLOG.md) · Sledovat · `backlog_euromod_cz_2026`

- EUROMOD je jediný institucionální model s českým pojistným OSVČ. Stabilní vydání J2.0+ končí systémem roku 2025,
  systém `CZ_2026` je zatím jen ve veřejné betě J2.54+ ze září 2026. Beta drží roční minimum hlavní činnosti 235 044 Kč,
  tedy stav před novelou č. 90/2026 Sb., a liší se tak od ČSSZ o pojistné 8 577 Kč. [EUROMOD](https://euromod-web.jrc.ec.europa.eu) · [Zpráva o české části](https://euromod-web.jrc.ec.europa.eu/sites/default/files/2026-02/Y16_CR_CZ.pdf)
- [Nabídka ke stažení](https://euromod-web.jrc.ec.europa.eu/download-euromod) 12. 12. 2026 stále uváděla jako poslední stabilní model J2.0+ a [jako betu J2.54+](https://euromod-web.jrc.ec.europa.eu/news-and-events/news/new-euromod-beta-release-2026q3). Rozhoduje
  verze modelu, nezávisle na vydání uživatelského rozhraní. Po ověření obou otevřených kalkulaček zůstává přínosem
  EUROMOD hlavně společný výpočet zaměstnance a OSVČ v jedné domácnosti.
- Po stabilním vydání se systémem `CZ_2026` spustit hypotetické domácnosti: zaměstnance a OSVČ s hlavní a vedlejší
  činností na několika úrovních zisku. Model nezaokrouhluje, počítá ročně a nezná paušální režim, měsíční zálohy ani
  dohody. Srovnání je proto strukturální s tolerancí desítek korun, ne na korunu.
- Balíček `euromod` pro Python má sestavení jen pro Windows a Linux na architektuře x86-64, na macOS potřebuje
  kontejner. Před zařazením mezi připravené položky zvážit, zda přínos proti formulářům a otevřeným kalkulačkám tuto
  práci vyváží.
- Zdroj položky je návrh Claude Fable 5.2 z 11. 12. 2026. Odhad pracnosti je střední až velký.
  [Srovnání s otevřenými kalkulačkami](../doc/overeni.md#otevřené-kalkulačky-osvč-a-mezd)
