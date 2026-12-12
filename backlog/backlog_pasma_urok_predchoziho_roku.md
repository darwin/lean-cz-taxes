# [backlog_pasma_urok_predchoziho_roku] Úrok z podnikatelského účtu při výběru paušálního pásma

- [Funkce admissible](../tools/flat_regime.py#L31-L36) převezme z minulého roku jen `osvc`. Vynechá `kapital.urokyPodnikatelskehoUctu`, který [roční model](../CzLaw/Zdp/PausalniRezim/Model.lean#L66) zahrnuje do rozhodných příjmů podle [§ 2a odst. 7 písm. b) ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#L131).
- Spustit `python3 tools/flat_regime.py vstup.json`. Nástroj nabídne všechna pásma a doporučí první za 109 928 Kč. Roční výpočet nad příjmy předchozího roku včetně koruny úroku dává 1 500 001 Kč a přípustná pásma 2 a 3. Z dostupných voleb pak vycházejí nejlépe výdaje paušálem za 196 020 Kč, druhé pásmo stojí 200 936 Kč.
- Předat ročnímu modelu všechny složky rozhodného příjmu a vymezit povolená pole `predchoziRok`. Přípustnost, pořadí i odstupy musí vycházet ze stejné nabídky.
- Porovnat nabídku s řádkem `pausalni: pripustna pasma § 2a/5` při úroku 0 a 1 Kč. Ověřit také, že běžný výnos `kapital.ostatni` příjmy pro pásma nezvýší.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je malý.

**`vstup.json`**

```json
{
  "rok": 2026,
  "predchoziRok": {"osvc": {"zivnost": 1500000}, "kapital": {"urokyPodnikatelskehoUctu": 1}},
  "odhad": {
    "osvc": {"zivnost": 1500000},
    "pojistne": {"duchodoveHlavniMesicu": 12, "zdravotniMinimumMesicu": 12}
  }
}
```
