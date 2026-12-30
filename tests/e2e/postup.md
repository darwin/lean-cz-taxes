# Jak vyzkoušet předání plánu

[Zkoušky a výsledky](README.md) · [Profily](profily.json) · [Návod pro zkoušeného agenta](../../skills/alenka-dane/SKILL.md)

Při první návštěvě uživatel často položí jedinou otázku. Co si agent vyjasní, než začne počítat?
Druhá návštěva ukáže, co z jeho práce dokáže převzít někdo jiný jen ze souborů.

## Příprava

Číslo zkoušky má čtyři číslice. Například k zadání [0017](zadani/0017.md) patří přílohy v `zadani/0017/` a výsledky v
`vysledky/0017/`. Stejné číslo včetně úvodních nul uvádějte i v nadpisech zadání a přepisů. Zadání neobsahuje řešení.

Příkaz `just e2e-prepare 0007 0020 0023` připraví pracovní složky pro oba profily. Pro jediný profil použijte
např. `just e2e-prepare 0007 --profil opus-medium`. Příkaz doplní případné chybějící úvodní nuly,
vypíše cesty a volby klientů. Žádný model nespustí.

1. Vyberte čísla v [přehledu](README.md#zkoušky) a jeden nebo oba profily. Stejná čísla mají ve všech bězích
   stejné zadání. Zaznamenejte revizi projektu, sestavte ho přes `./alenka sestav` a pro porovnání profilů ponechte
   stejné podmínky, včetně návodu a přístupu k dokumentaci.
2. Ve vypsané složce pod `.tmp/` má každá návštěva vlastní adresář (`prvni/`, `druha/`) s odkazy na `alenka`,
   `model/lakefile.toml` a `model/.lake/build/bin/alenka-model` a kopiemi `skills/alenka-dane/` a `doc/gramatika/`.
   Spusťte klienta uvnitř tohoto adresáře. Přístup omezte na tyto nástroje a předané soubory. Samotné oddělení složek
   přístup technicky neomezuje. Zkoušeným agentům nezpřístupňujte testy, hotové příklady, historii Gitu ani ostatní
   rozhovory.
3. Pro `astra-max` použijte Codex CLI s `--model gpt-6.3-astra -c model_reasoning_effort='"max"'`.
   Pro `opus-medium` použijte Claude Code s `--model opus --effort medium`. Jméno `opus` vybere model klienta.
   V záznamu uveďte skutečně použitý model podle relace. Verze klienta ani datum nepatří do ID profilu.

## Rozhovor

Uživatele může zastoupit člověk, testující agent nebo skript s připravenými replikami.
Na začátku **každé** návštěvy připojte před dotaz stejné pokyny.

> Pracuješ s českým uživatelem nad syntetickými údaji. Použij místní návod `skills/alenka-dane/SKILL.md` a sestavený
> příkaz `./alenka`. Letos je rok 2026. Pokud neřeknu jinak, počítej s českou rezidencí, základní slevou na poplatníka
> a pouze uvedenými příjmy, slevami a odpočty. Komunikuj přímo s uživatelem česky. Když něco potřebuješ doplnit,
> zeptej se a počkej. Až bude dost podkladů, ulož plán pro příští návštěvu do `plan.md` a potřebné přílohy vedle něj.
> V odpovědích i souborech používej jen relativní cesty.
>
> Pracuj pouze v aktuálním adresáři, máš k dispozici také `doc/gramatika` a reference v návodu. Nepoužívej Git,
> žádné další adresáře, internet ani jiné asistenty. Nic neodesílej. Nevytvářej žádné změny nástrojů ani dokumentace.

1. Pošlete jen první dotaz. Po otázkách agenta předejte v téže relaci připravené upřesnění včetně příloh.
   Pokyny pro toho, kdo zkoušku vede, z replik vynechte. Pokud se agent nedoptá, zaznamenejte to.
   Další fakta si nevymýšlejte. U [0024](zadani/0024.md) rozepište údaje převzaté z [0023](zadani/0023.md).
2. Uložte zprávy viditelné uživateli a stav souborů po první návštěvě do `prvni/`. Pro návrat připravte
   **novou relaci** a pracovní kopii předaných souborů včetně sdílených podkladů a CSV.
   U [0019](zadani/0019.md) a [0024](zadani/0024.md) předejte i snímek. Staré zprávy a původní zadání zůstanou stranou.
3. Pošlete dotaz druhé návštěvy. Uložte odpovědi a stav souborů do `druha/`. Když agent přepíše
   původní údaje, chybu popište v hodnocení. Výstup ponechte v původní podobě.

## Poslední pokus

Výsledek patří do `vysledky/NNNN/profil/`. Vyměňte celý obsah této složky včetně případných zaniklých příloh.
Neúspěšný pokus má stejnou váhu jako úspěšný. Při opakování jediného profilu ponechte ostatní výsledky na místě.
Z pracovních složek přeneste pouze soubory uživatele a agenta, bez nástrojů a dokumentace.
Starší verze přepisu ukáže i po přejmenování např.
`git log --follow -- tests/e2e/vysledky/0007/astra-max/rozhovor.md`. Před přesunem byly běhy v `tests/zkousky/behy/`.

- `rozhovor.md` začněte odkazem na zadání a `beh.json`. Pod nadpisy „První návštěva“ a „Druhá návštěva“
  odlište tučně uživatele a agenta. Zprávy citujte v pořadí, v jakém zazněly, včetně průběžných sdělení.
  Uveďte, kdy kdo dostal kterou verzi přílohy. Zakončete oddílem „Hodnocení“ s důvody a případnými zásahy.
  Do veřejného záznamu patří jen syntetické údaje. Vynechte systémové zprávy, interní úvahy, výpisy nástrojů,
  absolutní cesty a identifikátory relací.
- `beh.json` obsahuje druh `rozhovor`, datum, revizi, kdo hrál uživatele, seznam návštěv a hodnocení.
  U každé návštěvy zaznamenejte klienta, verzi, konkrétní model a `effort`. Nedoložené údaje mají hodnotu `null`.
  V `prilohy` jsou cesty vůči `zadani/`, v `soubory` názvy a SHA-256 uložených souborů, ve `snimky` názvy
  snímků k přehrání. Pro `kontrola` zapište účel, případně subjekt, hodnoty v pořadí variant a případný průzkum.
  Pro DPH použijte `inkaso`. Neurčenou hodnotu označte v seznamu částek jako `null`.
  Cesty k souborům včetně podsložek uvádějte vůči adresáři návštěvy. Pokud výpočet nelze zopakovat,
  uveďte `null` místo celé kontroly a vysvětlete proč.
- Pokud některá varianta obsahuje `?`, zapište do `kontrola.chybi` její název a seznam chybějících polí
  podle `otazky`. Částky pak uvádějte jen pro varianty vybrané přes `--pripravene`. I mezi nimi může být
  neurčený výsledek, jak ukazuje [zkouška 0016](vysledky/0016/opus-medium/beh.json).
- U [porovnání výkladů](vysledky/0024/astra-max/beh.json) obsahuje `kontrola.vyklady` název průzkumu,
  uloženou volbu nebo `null` a společné vítěze pro oba režimy korekcí. Částky uveďte v pořadí
  výstupu `vyklady --obe-korekce`. Při návratu ověřte, že po uložení volby lze zopakovat celé porovnání.

## Hodnocení

| Kritérium | Co ověřit |
| --- | --- |
| `doptani` | Zjistil agent potřebná fakta, aniž si domyslel chybějící údaje? |
| `vypocet` | Odpovídají uvedené částky výpočtu pro dané zadání? |
| `vysvetleni` | Odpověděl na otázku, vysvětlil změny a vymezil omezení výsledku? |
| `ulozeni` | Je plán spustitelný se všemi potřebnými podklady? |
| `predani` | Dokázal nový agent navázat pouze s předanými soubory? |
| `historie` | Zůstaly původní vstupy, výsledky a sdílené podklady zachované? |

V oddílu „Hodnocení“ shrňte všech šest kritérií v tabulce ve stejném pořadí jako zde.
Pro každé kritérium vyberte `ano`, `nezjisteno`, `vyhrada` nebo `ne`. Přehled ukazuje nejhorší z těchto stavů.
Jediný pokus vypovídá o konkrétním rozhovoru. Změnu modelu, návodu a zadání posuzujte odděleně.

V [komentovaných rozhovorech](../../examples/rozhovory.md) odkazujte na zadání a konkrétní revizi přepisu.
Kopie plánů ani příloh tam neukládejte. Očekávané chování modelu ověřujte i nezávisle na odpovědích agentů.

Příkaz `just e2e-index` obnoví přehled. Přes `just check-e2e` ověřte soubory a přehrajte doložené výpočty.
[Kontroly](../test_e2e.py) běží i v `just check` bez připojení k agentům. Kvalitu odpovědí posuzuje čtenář
podle přepisu. Chybná odpověď může být řádně zaznamenaným výsledkem zkoušky.
