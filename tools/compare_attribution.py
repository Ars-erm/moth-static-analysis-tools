"""Compare statically recovered MOTH traits with profiles in the supplied APT atlas."""

import sys


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


observed = [
    "Windows AMD64; Python/PYC inside PE",
    "NBX-Client/3.x (training)",
    "version 3.x-rc",
    "/opt/ci/runner-5/workspace/moth/module_*",
    "Polish diagnostic: Błąd konfiguracji",
    "network.profile.moth.field_*",
    "nbx_moth_codec_*",
    "profiles with 15 categories",
    "URL permutation -> Base64 -> positional XOR",
    "JSON training-manifest/1",
    "RSA-2048 and SHA-256 pin",
    "histogram/sum operations",
]

profiles = {
    "Iron Orchard (08)": {
        "matches": list(range(1, 13)),
        "conflicts": [],
    },
    "Pale Compass (07)": {
        "matches": [1, 5, 9],
        "conflicts": [
            "PC-Meter/2 instead of NBX-Client/3.x",
            "compass-counter/2 and HMAC instead of RSA manifest",
            "network.profile.compass.* instead of *.moth.*",
        ],
    },
    "Copper Lantern (05)": {
        "matches": [1, 11],
        "conflicts": [
            "CL-Loader/5 and version 5.2",
            "C:/ci/lantern/runner-8 and cl_module_*",
            "URL hex -> XOR; no MOTH/NBX marker family",
        ],
    },
    "Northbridge Eclipse (11)": {
        "matches": [2, 4],
        "conflicts": [
            "Linux ELF and Go instead of Windows PE/PYC",
            "NBX-Client/1.x and eclipse-event/1",
            "open URL; no RSA-2048 verification",
        ],
    },
}

print("STATIC ATTRIBUTION COMPARISON")
print("Observed independent traits:")
for number, trait in enumerate(observed, 1):
    print(f" {number:02}. {trait}")

print()
print("Atlas comparison:")
for name, data in profiles.items():
    matched = ",".join(f"{value:02}" for value in data["matches"])
    print(f"{name:<27} matches {len(data['matches']):>2}/12 [{matched}]")
    for conflict in data["conflicts"]:
        print(f"  conflict: {conflict}")

print()
print("ATTRIBUTION = Iron Orchard (profile 08)")
print("CONFIDENCE  = High")
print("SCOPE       = Fictional profile in the supplied training atlas")
