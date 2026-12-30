# Alenka na Windows přes WSL

[Backlog](../BACKLOG.md) · Technická vylepšení · `backlog_tech_windows_wsl`

[Instalaci](../doc/rychly-start.md#instalace) popisujeme pro macOS a Ubuntu 24.04, na kterém běží i
[kontroly na GitHubu](../.github/workflows/check.yml). Na Windows má Alenka fungovat ve stejném Ubuntu přes WSL 2.
Zatím jsme to nevyzkoušeli a návod chybí.

- Na čistých Windows 11 projít celou cestu od `wsl --install` přes `elan` a `./alenka sestav`
  až po `./alenka diagnostika`. Zapsat použité verze, místo na disku a dobu sestavení.
- Do instalace doplnit postup pro člověka, který Linux nezná. Projekt má ležet v domovské složce Ubuntu.
  Na [disku Windows](https://learn.microsoft.com/en-us/windows/wsl/filesystems) pod `/mnt/c` by se sestavoval pomaleji.
- Ukázat, jak si soubory předat. V Průzkumníku otevřít složku se scénáři a zprávou HTML, Alence zadat přiznání
  stažené ve Windows. Zprávu vyzkoušet i vytisknout v prohlížeči ve Windows.
- Soukromé výstupy zakládá Alenka s přístupem jen pro vlastníka. Na disku Windows se
  [toto omezení ve výchozím nastavení neuloží](https://learn.microsoft.com/en-us/windows/wsl/file-permissions).
  Doporučit vhodné umístění, případně na to u `--vystup` upozornit.
- Vyzkoušet [instalaci s agentem](../README.md#s-vlastním-agentem), který běží ve Windows, i s agentem spuštěným v Ubuntu.
- Potom upravit [README](../README.md#v-terminálu), rychlý start a [návod pro daňové poradce](../doc/pro-danare.md).

[Instalace WSL](https://learn.microsoft.com/en-us/windows/wsl/install) ·
[Platformy podporované Leanem](https://lean-lang.org/doc/reference/latest/platforms/)
