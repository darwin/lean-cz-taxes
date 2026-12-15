# Rozhodnutí o architektuře (ADR)

[Dokumentace](../doc/README.md) · [Vývoj](../doc/vyvoj.md) · [Pravidla projektu](../AGENTS.md)

## Kdy napsat ADR

Zapište rozhodnutí, ke kterému se bude další autor potřebovat vrátit. Patří sem například změna
zdroje právních textů, hranice mezi knihovnami nebo pravidla kompatibility uživatelských souborů.
Uveďte i zvažované možnosti a důvod, proč jsme je zamítli.

Běžné úpravy popište v commitu. Návody a specifikace udržujte v [dokumentaci](../doc/README.md),
výklad předpisů v [hranicích modelu](../doc/hranice-modelu.md) a [otázkách](../doc/otazky.md).
Plánovaná práce patří do [backlogu](../BACKLOG.md).

## Formát

Použijte datum rozhodnutí a krátký název bez diakritiky ve tvaru `YYYY-MM-DD-<slug>.md`.
Přidejte odkaz do indexu a ze záznamu odkažte na příslušnou specifikaci.

```markdown
# Titulek rozhodnutí

Datum: YYYY-MM-DD · Status: accepted

## Kontext

Co potřebujeme vyřešit a proč?

## Rozhodnutí

Co platí a za jakých podmínek?

## Zamítnuté alternativy

Jaké jiné možnosti jsme zvažovali a proč jsme je nepřijali?

## Dopady

Jaká omezení a povinnosti z rozhodnutí plynou?
```

ADR zachycuje platné rozhodnutí. Když se změní, upravte záznam a zachovejte zdůvodnění
zamítnutých alternativ. Překonané rozhodnutí odstraňte i z indexu. Historii uchovává Git.

## Index

| Datum | Rozhodnutí |
| --- | --- |
| 2026-12-15 | [Jedna verze zápisu pro propojené scénáře](2026-12-15-verze-scenaru.md) |
