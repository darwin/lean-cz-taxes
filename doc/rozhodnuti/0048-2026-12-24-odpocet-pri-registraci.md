# Rozhodnutí 0048 – Odpočet z nákupů před registrací k DPH

Datum: 2026-12-24 · Stav: přijato

## Kontext

Nový plátce odečte daň i z dřívějších nákupů, které má ke dni registrace v obchodním majetku (§ 79). Nárok závisí na
stáří nákupu, zbytku zásob a u dlouhodobého majetku na zbývajících letech. Evidence dosud takový nákup vedla bez nároku.

## Rozhodnutí

1. Nárok zakládá pole `zbyvaKRegistraci` se základem té části nákupu, která k registraci zbyla. Bez něj se nic nemění.
2. Odpočet má jediný možný den, a proto ho výpočet zařadí sám. Pole `uplatneni` se u takového nákupu odmítne.
3. Podmínky ověřuje výpočet. Když splněné nejsou, vyjde nula a důvod. Porovnání dvou dnů registrace tak projde celé.
4. Zbývající roky vycházejí z roku nákupu, u postupně vznikajícího majetku z roku uvedení do užívání.
5. Odpočet je samostatný záznam na řádku 45. Náklady sníží až v roce registrace, aby se nepřepisovaly dřívější roky.

## Zamítnuté alternativy

- Automatický odpočet ze všech nákupů za dvanáct měsíců by započetl i spotřebovaný materiál a služby.
- Zbytek zadaný v procentech by u zásob vyžadoval přepočet z účetní hodnoty, kterou podnikatel zná v korunách.
- Chyba při nesplněné lhůtě by znemožnila srovnat dřívější a pozdější registraci.

## Dopady

Nákup má tři nová nepovinná pole a ve výstupu `registrace`. [Návod](../dph.md#nákupy-před-registrací) popisuje zápis,
[hranice modelu](../hranice-modelu.md#nákupy-před-registrací) nepokryté případy.
