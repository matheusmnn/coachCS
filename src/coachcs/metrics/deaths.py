from __future__ import annotations

# Mapa arma -> balde de causa de morte. Default "outro".
_BUCKETS = {
    # granada (inclui dano de fogo de molotov/incendiária)
    "hegrenade": "granada",
    "inferno": "granada",
    "molotov": "granada",
    "incgrenade": "granada",
    # rifles
    "ak47": "rifle",
    "m4a1": "rifle",
    "m4a1_silencer": "rifle",
    "m4a4": "rifle",
    "galilar": "rifle",
    "famas": "rifle",
    "aug": "rifle",
    "sg556": "rifle",
    "sg553": "rifle",
    # snipers
    "awp": "sniper",
    "ssg08": "sniper",
    "scar20": "sniper",
    "g3sg1": "sniper",
    # pistolas
    "glock": "pistol",
    "usp_silencer": "pistol",
    "hkp2000": "pistol",
    "p2000": "pistol",
    "deagle": "pistol",
    "revolver": "pistol",
    "p250": "pistol",
    "tec9": "pistol",
    "fiveseven": "pistol",
    "cz75a": "pistol",
    "elite": "pistol",
}


def bucket_for_weapon(weapon: str) -> str:
    return _BUCKETS.get(weapon, "outro")
