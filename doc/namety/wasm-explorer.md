# Daňové scénáře v prohlížeči (WASM Explorer)

[Náměty a rešerše](README.md) · 20. 12. 2026

## Motivace

„Kolik mi zbude, když vezmu ještě jednu zakázku?“ Cenu teprve domlouvám a výdaje znám jen odhadem.
Chci si projít celé rozpětí možných cen. Kdy se v něm dostanu přes hranici prvního pásma paušálního režimu?
Kolik by musela zakázka vynést, aby mi po zaplacení daně a pojistného zbylo víc než bez ní?

Kolegovi můžu poslat [zprávu o variantách](../nastroje.md#zpráva-o-variantách). Vidí v ní, co jsem spočítal,
ale sám by rád vyzkoušel jiné výdaje. Při konzultaci zase daňový poradce potřebuje klientovi ukázat,
který předpoklad rozhoduje a co se stane, když neplatí. Kdo nemá projekt nainstalovaný,
musí si dnes o přepočet s novými údaji říct.

**Cílem je, aby kdokoli s odkazem mohl přímo v prohlížeči změnit zadání, najít zlom ve výpočtu
a vysvětlit, co ho způsobilo.**

## Návrh

WASM Explorer by nabídl na webu příklady podle životních situací. U každého by bylo vidět, pro který rok
platí a s čím počítá. V [příkladu živnostníka](../../examples/scenare/osvc.md) bych mohl prozkoumat tři otázky.

1. **Kolik mi zbude?** Změním odhad tržeb nebo výdajů. Hned vidím nový zůstatek pro každou ze tří variant
   s výdajovým paušálem, se skutečnými výdaji a s paušálním režimem od začátku roku.
2. **Kde se pořadí variant obrátí?** V grafu [průběhu odvodů](../nastroje.md#průběh-odvodů-přes-rozsah-příjmu)
   si přiblížím okolí zlomu a porovnám vedle sebe výsledky pro dvě částky, které se liší o korunu.
3. **Proč se výsledek změnil?** S poradcem si v rozpisu ukážeme, kolik z rozdílu připadá na daň a kolik na pojistné.
   U změněné podmínky najdeme příslušné ustanovení i [předpoklady modelu](../hranice-modelu.md#paušální-režim).
   Vidíme tak, co ještě potřebujeme ověřit pro můj případ.

Odkaz by všem otevřel stejný vzorový příklad ve stejné verzi modelu. Vlastní částky by zůstaly v prohlížeči. Stránka by
je nevkládala do odkazu ani neposílala na server. Překlad do WebAssembly (WASM) by umožnil spouštět v prohlížeči stejný
výpočet v Leanu jako v příkazu `alenka-model`. Daňová pravidla bychom udržovali na jednom místě.

## Co jsme vyzkoušeli

V místní větvi `wasm`, která není na GitHubu, je v adresáři `tools/explorer/` prototyp pro jednu živnost v roce 2026.
Při sestavení se scénář, model a ovládání spojí do souboru `report/explorer.html`.
Uživatel může měnit roční tržby od 1 200 000 do 1 800 000 Kč posuvníkem, zadáním částky nebo po koruně.
Zaplacené výdaje zůstávají ve všech variantách 1 000 000 Kč.

V Chromu s vypnutou sítí jsme otevřeli místní soubor a zkusili tři částky kolem hranice prvního pásma.
Tabulka ukazuje, kolik podle modelu zbude po zaplacení výdajů, daně a pojistného.

| Roční tržby | Výdajový paušál | Skutečné výdaje | První pásmo od ledna |
| ---: | ---: | ---: | ---: |
| 1 499 999 Kč | 303 979 Kč | 335 890 Kč | 390 071 Kč |
| 1 500 000 Kč | 303 980 Kč | 335 876 Kč | 390 072 Kč |
| 1 500 001 Kč | 303 981 Kč | 335 876 Kč | 303 981 Kč |

Při tržbách 1 500 000 Kč stačí kliknout na **+1 Kč** a ve třetí variantě zbude o **86 091 Kč méně**.
Stránka vysvětlí, že po překročení hranice model v tomto scénáři přechází na běžný výpočet daně a pojistného.
Kolega si pak může posuvníkem sám najít, při jakých vyšších tržbách mu v této variantě opět zbude alespoň 390 072 Kč.

## Zdroje a rozsah ověření

- Návod k prototypu lze ve větvi `wasm` přečíst příkazem `git show 463f02e9edca:tools/explorer/README.md`.
  Soubor `Main.lean` v témže adresáři propojuje stránku s ročním výpočtem, `check.py` porovnává výstup s `dpfo --data`.
- U všech tří vstupů jsme 20. 12. 2026 porovnali místní ukázku s `dpfo --data` z větve `main` (`36f3a99a1413`).
  Částky se shodovaly. U obou krajních vstupů se v JSON lišila pouze cesta k
  [dokladu korekce](../../validation/formulare/dpfdp7-prilohy.json), který se mezitím přesunul do `validation/`.

## Distribuce výpočetního modelu

Jeden balíček pro dané vydání by mohl sloužit stránce v prohlížeči i [aplikaci Claude Cowork](claude-cowork.md)
přes Node.js. V prohlížeči by vstup připravila stránka. V Coworku by stávající nástroje v Pythonu přeložily
uživatelův Markdown a zkontrolovaly, zda jsou údaje pro jeho otázku úplné.

### Co by stačilo pro první porovnání

Začali bychom rozhraním [`alenka-model --data`](../vystup.md#co-předat-dalšímu-programu). Modul by přijal
text JSON a vrátil výsledky s rozbaleným vstupem nebo chybu. JavaScript by předával text beze změny,
aby se desetinné částky cestou nezaokrouhlily. Dědění variant i daňová pravidla by dál počítal Lean.

Dne 30. 12. 2026 jsme v Leanu přímo zavolali [`assessAnnual`](../../model/CzTax/Views.lean)
a [`assessmentData`](../../model/CzTax/Data.lean). Položku `vstup` jsme doplnili stejně jako
v [hlavním programu](../../model/Main.lean).
U pěti příkladů se výsledný JSON shodoval bajt po bajtu s výstupem `alenka-model --data`.
Šlo o [živnost](../../examples/scenare/osvc.md), [nájem](../../examples/scenare/najem.md),
[dar](../../examples/scenare/dar-v-podkladech.md), [práci](../../examples/scenare/prace.md)
a [zaokrouhlení haléřů](../halere.md). Obě strany tohoto porovnání běžely mimo WebAssembly.

U živnosti si příkazy `over`, `porovnej` a `spocitej --json --souhrn` vystačily s tímto rozhraním
bez čtení textů předpisů. Pro takové porovnání bychom mohli vynechat znění z e-Sbírky. Pro
[úplný doklad s citacemi](../vystup.md#doklad-v-json) používá Alenka také `--bundle` a příslušná znění.

### Možnosti překladu

- **[Lasm](https://github.com/Millillion/lasm).** Prototyp ve větvi `wasm` použil Lasm 0.11.0 s Leanem 4.35.0
  v odděleném sestavení. Nejprve bychom ověřili, zda lze stejným postupem sestavit model pro prohlížeč i Node.js
  s [verzí Leanu v projektu](../../model/lean-toolchain), při rešerši 4.36.0.
- **[Lean VIR](https://github.com/leanprover/lean-vir/tree/v4.36.0).** Ve WASM běží interpret, který načte
  mezikód vybraných funkcí. Z prohlížeče i Node.js ho lze volat přes
  [rozhraní pro JavaScript](https://github.com/leanprover/lean-vir/blob/v4.36.0/docs/guides/JS_API.md).
  [Příprava balíčku](https://github.com/leanprover/lean-vir/blob/v4.36.0/docs/reference/GENERATE_PACKAGE.md)
  vyžaduje nový systém modulů Leanu. Při zkoušce Lean odmítl importovat `CzTax.Views` ze souboru s hlavičkou
  `module`. Museli bychom prověřit i závislosti ročního výpočtu.
- **[Emscripten](https://emscripten.org/docs/compiling/Building-Projects.html).** Lean už generuje kód v C.
  Pro WASM bychom museli přeložit a spojit také běhové prostředí a potřebné knihovny.
  [Nastavení sestavení Leanu](https://github.com/leanprover/lean4/blob/v4.36.0/src/CMakeLists.txt)
  s Emscriptenem počítá. Tuto cestu jsme s Alenkou nezkoušeli.

### Jak ověřit přenositelný balíček

Při vydání bychom ověřili důkazy v Leanu a zvlášť porovnali výstup balíčku v prohlížeči i Node.js s nativním
programem ze stejných zdrojů. Vedle částek kolem hranic a haléřů bychom kontrolovali rozbalené varianty,
korekce i odmítnutí chybných vstupů. Ke [kontrole otisků](../rozhodnuti/0031-2026-12-20-sestaveny-model.md)
by přibyly všechny části balíčku včetně spouštěcího skriptu a případného mezikódu.

## Otevřené otázky

- Které údaje potřebuje člověk měnit sám a které má smysl nabídnout až při podrobnějším rozboru s poradcem?
- Dokáže kolega z odkazu bez dalšího vysvětlení najít zlom a říct, za jakých předpokladů se ho týká?
- Jak dlouho potrvá první načtení z webu a jak rychle se budou varianty přepočítávat na telefonu?
