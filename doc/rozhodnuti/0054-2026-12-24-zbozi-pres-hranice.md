# Rozhodnutí 0054 – Zboží přes hranice

Datum: 2026-12-24 · Stav: přijato

## Kontext

Evidence DPH znala přes hranice jen služby. Zboží z EU, dovoz, dodání do EU a vývoz odmítala. U zboží přitom místo
plnění neurčuje sídlo odběratele, ale pohyb zboží, a den přiznání se řídí jiným pravidlem než u služeb.

## Rozhodnutí

1. Doklad zůstává v tabulkách `nakupy` a `prodeje`. Pohyb zboží popisuje jediné pole, `odkud` u nákupu a `kam` u
   prodeje.
2. O osvobození rozhoduje doložená skutečnost ze vstupu, tedy `prepravaDolozena` a `vyvezeno`. Bez ní zůstává česká daň.
3. Limit neplátce 326 000 Kč se počítá ze všech nákupů zboží z EU v evidenci. Starší překročení a dobrovolné zdanění
   zapíše uživatel jedním dnem do `porizeniZboziOd`.
4. Cena dovozu a základ daně jsou dvě různé hodnoty. Cena jde do nákladů, základ daně se skládá z údajů celního
   rozhodnutí. Dopravce má vlastní doklad, takže se doprava v nákladech neobjeví dvakrát.
5. Kde výpočet předpokládá něco, co evidence neví, vrátí `predpoklad` i pole, kterým ho uživatel upřesní.

## Zamítnuté alternativy

- Odvodit pohyb zboží ze země dodavatele nebo odběratele by selhalo u zboží předaného v Česku a u skladu v jiném státě.
- Vyžadovat potvrzení limitu od neplátce při každém nákupu by zatížilo i drobné objednávky.
- Samostatná tabulka dovozu by oddělila cenu od odpočtu a zdvojila platby i opravy.

## Dopady

Prodej zboží s polem `odberatel` nově potřebuje `kam`. [Návod](../dph.md#zboží-přes-hranice) popisuje zápis,
[hranice modelu](../hranice-modelu.md#zboží-přes-hranice) nepokryté případy.
