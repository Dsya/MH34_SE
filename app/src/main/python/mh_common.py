# -*- coding: utf-8 -*-
"""mh_common.py - bagian yang dipakai bersama MH4U dan MH3U: parser daftar nama, ikon, grup kategori."""
import os, re, zlib

M32 = 0xFFFFFFFF
ZENNY_MAX = 9999999  # batas zenny game


def parse_names(text):
    names = []
    for line in text.splitlines():
        p = line.split("\t")
        if len(p) == 2:
            n = p[1]
            if len(n) >= 2 and n[0] == n[-1] == '"':
                n = n[1:-1]
            names.append(n)
    return names



# ------------------------------------------------------------ Ikon ---------
# Ikon dibaca dari folder icon/ di sebelah script ini.
# Nama file: MH4U-<Kategori>_Icon_<Warna>.png  (mis. MH4U-Bone_Icon_Gray.png)
# Item yang kategorinya belum punya ikon di folder akan tampil sebagai lencana
# teks kecil. Kalau nanti kamu menambah ikon baru (Claw, Scale, Herb, Ore, dst.)
# cukup taruh di folder icon/ lalu restart server; otomatis terpakai.
ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon")
ICON_RE = re.compile(r"^(MH[34]U)-([A-Za-z0-9_]+)_Icon_([A-Za-z0-9_]+)\.png$")
COLORS = ["Blue", "Brown", "Emerald", "Gray", "Green", "Light_Blue", "Light_Green",
          "Moss", "Orange", "Pink", "Purple", "Red", "White", "Yellow"]
AVAIL = {}   # MH4U: kategori -> set warna yang tersedia
AVAIL3 = {}  # MH3U (sprite asli game dari exd_icon): kategori -> set warna yang benar-benar dipakai game

# key, label, singkatan lencana, warna lencana
GROUPS = [
    ("potion", "Ramuan", "POT", "#4fae6a"),
    ("ammo", "Amunisi", "AMO", "#c9a14a"),
    ("bomb", "Bom & Jebakan", "BOM", "#d9694a"),
    ("tool", "Alat", "ALT", "#8a9bb0"),
    ("food", "Makanan", "FOD", "#c77a5a"),
    ("plant", "Herba & Jamur", "HRB", "#7fb347"),
    ("ore", "Bijih & Permata", "ORE", "#6fb3d9"),
    ("critter", "Ikan & Serangga", "BUG", "#a3c94f"),
    ("bone", "Tulang", "BON", "#d8d2c0"),
    ("sphere", "Armor Sphere", "SPH", "#8fa6e0"),
    ("charm", "Charm", "CHM", "#5fc4a8"),
    ("jewel", "Jewel", "JWL", "#b88fd9"),
    ("part", "Material Monster", "PRT", "#d6a05a"),
    ("ticket", "Tiket, Koin & Harta", "TKT", "#e0c04a"),
    ("book", "Buku & Data", "BUK", "#b9774f"),
    ("decor", "Dekorasi Rumah", "DEK", "#c9a0dc"),
    ("misc", "Lainnya", "???", "#9a958b"),
]


def scan_icons():
    AVAIL.clear()
    AVAIL3.clear()
    try:
        files = os.listdir(ICON_DIR)
    except OSError:
        return
    for f in files:
        m = ICON_RE.match(f)
        if m:
            (AVAIL3 if m.group(1) == "MH3U" else AVAIL).setdefault(m.group(2), set()).add(m.group(3))


def hc(s):
    """Warna stabil dari teks: nama yang sama selalu dapat warna yang sama."""
    return COLORS[zlib.crc32(s.encode("utf-8")) % len(COLORS)]


def pick(n, table, default):
    for pat, val in table:
        if re.search(pat, n):
            return val
    return default


# Urutan warna pengganti terdekat bila warna yang diminta tidak dipakai game (khusus MH3U).
NEAR = {
    "Moss": ["Green", "Light_Green", "Emerald"], "Light_Green": ["Green", "Yellow", "Emerald"],
    "Green": ["Light_Green", "Emerald", "Moss"], "Emerald": ["Green", "Light_Blue", "Blue"],
    "Brown": ["Orange", "Yellow", "Gray", "Red"], "Orange": ["Yellow", "Red", "Brown"],
    "Yellow": ["Orange", "Light_Green", "White"], "Red": ["Orange", "Pink", "Purple"],
    "Pink": ["Red", "Purple", "Orange"], "Purple": ["Pink", "Blue", "Red"],
    "Blue": ["Light_Blue", "Purple", "Emerald"], "Light_Blue": ["Blue", "Emerald", "White"],
    "Gray": ["White", "Blue", "Light_Blue"], "White": ["Gray", "Light_Blue", "Yellow"],
}


def norm_color3(cat, color):
    """Warna MH3U yang benar-benar ada di game untuk kategori ini (terdekat dengan warna yang diminta)."""
    have = AVAIL3.get(cat)
    if not have or color in have:
        return color
    for c in NEAR.get(color, []):
        if c in have:
            return c
    return sorted(have)[0]
