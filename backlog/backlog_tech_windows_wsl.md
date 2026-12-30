# Alenka na Windows přes WSL

[Backlog](../BACKLOG.md) · Technická vylepšení · `backlog_tech_windows_wsl`

[Postup pro Windows](../doc/rychly-start.md#windows) jsme vyzkoušeli na Windows 11 s Ubuntu 26.04, které už bylo nainstalované. Příkazy jsme spouštěli
vzdáleně, ne v okně Ubuntu. Zbývá ověřit to, na co nový uživatel narazí jako první.

- Na čistých Windows 11 projít `wsl --install` včetně restartu, prvního spuštění Ubuntu a volby jména a hesla.
  Totéž zkusit na Windows 10.
- V okně Ubuntu otevřít složku přes `explorer.exe .`, upravit scénář v Poznámkovém bloku a zprávu HTML vytisknout
  tlačítkem v prohlížeči.
- Vyzkoušet [instalaci s agentem](../README.md#s-vlastním-agentem), který běží ve Windows, i s agentem spuštěným v Ubuntu.
- Soukromé výstupy zakládá Alenka s přístupem jen pro vlastníka. Na disku Windows se
  [toto omezení ve výchozím nastavení neuloží](https://learn.microsoft.com/en-us/windows/wsl/file-permissions).
  Rozhodnout, zda na to u `--vystup` upozornit přímo v programu.

[Instalace WSL](https://learn.microsoft.com/en-us/windows/wsl/install) ·
[Platformy podporované Leanem](https://lean-lang.org/doc/reference/latest/platforms/)
