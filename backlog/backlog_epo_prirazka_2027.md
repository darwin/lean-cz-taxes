# [backlog_epo_prirazka_2027] Přirážka a zálohy v přiznání za rok 2027

Po zveřejnění formuláře EPO za rok 2027 ověřit [výklad § 16ab a § 38a](../doc/otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a). Vychází z položky
`backlog_prirazka_v_posledni_dani`.

- Dne 12. 12. 2026 šlo v [plném přiznání](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) přepsat pole roku na 2027. Po přenosu do formuláře ale kontrola stránky
  odmítla rok a vyjmenovala povolené roky 2024, 2025 a 2026. Samotné zobrazení přepsaného roku nestačí.
- Zadat syntetickou živnost s příjmem 800 000 Kč, výdajovým paušálem 60 %, ostatními příjmy podle § 8 ve výši 50 001 Kč
  a přihlášením k přirážce po celý rok v prvním pásmu. Ověřit stránku záloh bez dětí, se dvěma dětmi a bez přirážky
  podle `test_year_2027` v [testech CLI](../tests/test_cli.py).
- Zapsat skutečné hodnoty, verzi a datum do `validation/formulare/`, případnou odchylku vysvětlit a aktualizovat otázku
  12. Nic neodesílat.
