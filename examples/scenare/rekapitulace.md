# Kontrola výpisu podle druhů plateb

Mám smyšlený [rozpis hotovosti](rekapitulace/zdroj.csv) za rok 2026. U každé platby znám její ID, typ,
vazbu na doklad a den platby `den`. U obchodů znám i den obchodu. Sloupec `zmena` zachycuje přírůstek
nebo úbytek hotovosti v původní měně. Formát, kurzy, smlouva i podklady k posouzení jsou vymyšlené.

Z nezávislé rekapitulace přebírám [vypořádané zůstatky](rekapitulace/zustatky.csv)
a [mezisoučty](rekapitulace/mezisoucty.csv) za některé druhy. Hrubé obraty ani počty v ní nejsou.
Na konci roku držím jednu otevřenou opci. Na začátku jsem žádnou neměl.

## Kam patří jednotlivé platby

- **C02 a C03** patří k objednávce O7. V přehledu obchodů má dvě plnění T1 za 60 a T2 za 40 EUR.
  Akcie dosud držím. Obchody z 30. prosince 2025 změnily hotovost 2. ledna 2026.
  Počáteční stav 1 000 EUR je vypořádaný zůstatek z konce roku 2025.
- **C04 a C07** jsou hrubá [dividenda a její platná srážka](rekapitulace/dividendy.csv) k D1.
  C07 patří do `broker.udalosti.C04.srazka`. Původní stržení C05 a jeho storno C06 zůstávají
  v hotovosti. C08 a C09 se týkají náhrady dividendy N1 vyplacené téhož dne.
- **C10 až C12** jsou úroky. Pro první dva platí společný soupis U, třetí má na řádku vlastní posouzení.
- **C16 a C17** tvoří směnu F1. C18 je samostatný poplatek ve francích. Všechny tři řádky mají `par = fx`.
- **C19** je definitivní prémie za [vypsanou opci](rekapitulace/opce.csv). V přehledu kontraktů
  očekávám příjem 2 000 Kč.

V [dalších pohybech](rekapitulace/pohyby.csv) jsou všechny řádky kromě C04, C07 a C19.
Posouzení odkazují na samostatné rozpisy mimo příklad. Do výpočtu se z nich automaticky nic nepřenáší.
Příklad slouží ke kontrole přepisu, výsledná daň nezahrnuje samostatné rozpisy.

```berne
verze 1
rok 2026
varianta Rekapitulace
    zamestnani = 600000
    broker.vypisDo = 2026-12-31
    broker.metodaKurzu = denni
    broker.zaklad = obecny
    broker.udalosti = csv rekapitulace/dividendy.csv
    broker.uplnyPocatek = ano
    broker.kontrakty = csv rekapitulace/opce.csv
    broker.konecnePozice.callA.mnozstvi = 1
    broker.konecnePozice.callA.doklad = "Roční stav A1"
    broker.dalsiZbytkove.prijmy = 0
    broker.dalsiZbytkove.vydaje = 0
    volbaVykladu.kontrakty = "derivatives.contracts.mechanism"
    broker.overitHotovost = ano
    broker.pohyby = csv rekapitulace/pohyby.csv
    broker.zustatky = csv rekapitulace/zustatky.csv
    broker.mezisoucty = csv rekapitulace/mezisoucty.csv
    broker.posouzeni.nakupAkcie = "Dosud držené nákupy v evidenci O7"
    broker.posouzeni.srazka = "C05 a C06 se ruší, platná srážka je u D1"
    broker.posouzeni.nahradaDividendy = "Samostatný soupis N1"
    broker.posouzeni.srazkaNahrady = "Srážka přiřazená k N1"
    broker.posouzeni.urok = "Samostatný soupis U"
    broker.posouzeni.poplatek = "Náklad v rozpisu P1"
    broker.posouzeni.dphPoplatku = "Daň u nákladu P1"
    broker.posouzeni.vraceniKapitalu = "Samostatný rozpis K1"
    broker.posouzeni.poplatekSmeny = "Náklad v rozpisu směny F1"
    broker.posouzeni.kratkyProdej = "Samostatný rozpis S1"
    broker.posouzeni.rabat = "Samostatný rozpis B1"
```

## Ověření

<!-- overit -->
```bash
./berne kontrakty examples/scenare/rekapitulace.md --striktni
./berne over examples/scenare/rekapitulace.md --ucel dan --striktni
```

Výsledek má 21 pohybů a 14 ověřených mezisoučtů. Zůstatky jsou 1 397,58 EUR, 258,0000000001 USD
a 4,87999999999999999999 CHF. V místní kopii změňte C12 z `urok` na `vraceniKapitalu`.
Zůstatky zůstanou stejné. U úroků bude chybět 0,50 EUR a u vrácení kapitálu přebývat 0,50 EUR.

Další kontroly popisuje [návod k převodu](../../skills/cz-taxes/references/vypisy.md).
