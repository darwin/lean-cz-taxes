"""Overene otisky verejnych podkladu. Zmeny posuzujeme rucne, kontrola je neprepisuje."""

import hashlib
import re

from epo_xml import FULL, SHORT, FULL_2020, OLD_FULL, OLD_SHORT, ORDER

SCHEMAS = {form: f"https://adisspr.mfcr.cz/adis/jepo/schema/{form.lower()}_epo2.xsd" for form in ORDER}
CSSZ = "https://www.cssz.gov.cz/documents/20143/3201321/"
FORMS = "https://financnisprava.gov.cz/assets/tiskopisy/"

ATTACHMENTS = re.compile(rb"\((PP_\w+(?:\|PP_\w+)+)\)")


def fingerprint(content):
    """Server EPO nevydava kody priloh ve schematu vzdy ve stejnem poradi. Pred vypoctem otisku je seradime."""
    ordered = ATTACHMENTS.sub(lambda codes: b"(" + b"|".join(sorted(codes[1].split(b"|"))) + b")", content)
    return hashlib.sha256(ordered).hexdigest()


# XSD sdilime s testy EPO. Otisky PDF overeny 20. 12. 2026.
HASHES = {
    SCHEMAS[FULL_2020]: "6ecf72925e2f0dcb7e9500a8b62e64f7cb75d0bf6ca816269b7caf7291ec17a3",
    SCHEMAS[OLD_FULL]: "160ca471e7f6903fe610487dea41f471c68825345325b71345fc554309c42b8a",
    SCHEMAS[OLD_SHORT]: "ff93f40284d96e699daf22a27e7fd2851535d981b7fbe1017012af9bd583080c",
    SCHEMAS[FULL]: "78e5a93bf6614b1ba1a611fef5af63652786dced31578273437d6d63ac2b23c0",
    SCHEMAS[SHORT]: "62b2d86ee269c2e46a078edc93aabc75f3f386c2362ec7b0a78e80bd90cd980e",
    FORMS + "5405-1_33.pdf": "7cbb7b21f221e41149cb44e4e422be2ec2c6a1ef39b60a0b215b83d7c863968a",
    FORMS + "5405-1_34.pdf": "331dc641b4510007ceaa04774843f7c12e4c67bd5d886dc01c58a3276ae70204",
    FORMS + "5405-D-1_10.pdf": "08f3d093f2f22e52097354d65ed3a0c02962da3e613de0c0fb5fa1b0e9eeba54",
    FORMS + "5405-D-1_11.pdf": "2714c4f34ef18f37477e4772b4a3b9cf9ac6157239b78414c4911faf1e37037a",
    FORMS + "5405-P2_21.pdf": "e303d26a5fe23b3b4db0e270a20504fd3eab9991cea30be1c644a3534e64ad3a",
    FORMS + "5405-P2_22.pdf": "76e69a0876fe9e02f8c61b205e40b8f7d565a15b9b3b30b22c542f91343f74e6",
    FORMS + "5405-P3_21.pdf": "8983a034941ae1490a88efc77fda354fb0cd9ce46ea5948994427e7f1286a79f",
    FORMS + "5405-P3_22.pdf": "196cb9c0baa1ddf0f8cc4eed3b96311287cf7a0244011490d36d4ef51a652576",
    FORMS + "5405_30.pdf": "7633b07089cd8b8fdf0244d32859f21364fe514717aec9bc02f41414ad4ec32b",
    "https://www.vzp.cz/formulare/prehled-osvc-2025.pdf":
        "7cbaf7564fc42d5a34790016610421a17a18cb4d77216f639ef6ba49cf52b411",
    "https://www.vzp.cz/formulare/prehled-osvc-2025-pouceni.pdf":
        "b6fc635853981411f71483aa14d36c17c16eb2840403a5c3438fa2d9782d46bd",
    "https://www.ozp.cz/web/files/formulare/OSVC_2025_OZP_web.pdf":
        "f6fa59821f2493535dbb75c0cdf495f2774f5681d23bc25318db0c8e433cf5cd",
    "https://www.vozp.cz/assets/prehled-osvc-za-rok-2025-%28elektronicky-pdf-formular-pro-vyplneni-na-pc%29.pdf":
        "329270fc1b76f76a6dfcf2a973a7d0371e1c5c0511be0cf71731337fbc6e7b66",
    "https://eportal.cssz.cz/documents/20122/35805/OSVC_2025_Pokyny%2Bk%2Bvypln%C4%9Bn%C3%AD.pdf":
        "3c70c766f7fb5ec8f78d696e5a32da024fe21c01c17de8de84a59cc038c61698",
    CSSZ + "OSVC25%2BRozhodn%C3%A9%2B%C4%8D%C3%A1stky.pdf/7cc1a387-fad8-bec3-520e-8a4a788f61ac":
        "4e102b8374083b4dee8ff340f2d4a4cec65a57d8de6bfc35c9c641827426ed2f",
    CSSZ + "OSVC25+Zad%C3%A1n%C3%AD+pro+program%C3%A1tory.pdf/6a916774-8f0a-31a0-c914-26d0e545c1ea":
        "28572c25fd312979fb13e989d1ff7d8f4c53a13ab8574ecfd10dfac781d5c26c",
}
