# [backlog_rozsah_roku_2027_v_navodech] Rozsah roku 2027 v přehledu modelu a návodu k akciím

- [Anglický úvod](../README.md#L10) končí rokem 2026. [Tabulka parametrů](../doc/hranice-modelu.md#L12) označuje hranici DPP v roce 2027 za nevyhlášenou, zatímco [oddíl o roce 2027](../doc/hranice-modelu.md#L165) i [AgreementYear.threshold](../CzLaw/Zdp/Dpfo/Agreements.lean#L13-L16) uvádějí 12 500 Kč.
- [Návod k prodeji akcií](../doc/vstup.md#L294) vylučuje rozdělení přes konec roku 2026. [Test prodeje](../tools/test_cli.py#L438-L460) už ověřuje variantu prosinec 2026 a leden 2027. Omezení se dnes projeví až při přechodu do roku 2028.
- Sjednotit přehled období, tabulku a návod. Omezení rozdělení prodejů popsat podle dostupnosti následujícího roku. Zkontrolovat popis proti testům hranice DPP a rozdělení nákupů na obou koncích rozsahu.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.
