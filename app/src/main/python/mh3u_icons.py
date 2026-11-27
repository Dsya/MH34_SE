# -*- coding: utf-8 -*-
"""mh3u_icons.py - ikon asli per item MH3U (tipe-warna, nama file sprite exd_icon).
Sumber: halaman item mh.mtwildwood.net/mh3u/items (nama berkas ikon = <tipe>-<warna>.webp, urutan game).
Format baris: "tipe-warna: nama; nama; ...". Cakupan: item dari Book of Combos sampai S.Zin Skymerald (+ Royal Honey).
Item di luar cakupan memakai klasifikasi otomatis di mh3u.py (warnanya dibatasi ke warna yang dipakai game)."""

TYPE_CAT = {1: "Smoke_Bomb", 2: "Ball", 3: "Bomb", 4: "Meat", 5: "Bait", 6: "Fish", 7: "Box", 8: "Whetstone",
            9: "Dung", 10: "Monster_Part", 11: "Bone", 12: "Binoculars", 13: "Mushroom", 14: "Bugnet",
            15: "Hide", 16: "Herb", 17: "Pickaxe", 18: "Barrel", 19: "Seed", 20: "Spit", 21: "Bug", 22: "Trap",
            23: "Spiderweb", 24: "Scale", 25: "Medicine", 26: "Egg", 27: "Ammo", 28: "Ore", 29: "Husk",
            30: "Map", 31: "Horn", 32: "Claw", 33: "Webbing", 34: "Question_Mark", 35: "Coin", 36: "Sac",
            37: "Book", 38: "Ticket", 39: "Knife", 40: "Decoration", 41: "Boomerang", 42: "Coating",
            43: "Bottle", 44: "Pouch", 48: "Torch", 49: "Harpoon", 50: "Meal_Ticket", 51: "Objet",
            52: "Rare_Part", 53: "Charm", 54: "Armor_Sphere", 55: "Pallium", 60: "Gold_Pile", 63: "Shell"}
COLORS = ["White", "Red", "Green", "Blue", "Yellow", "Purple", "Light_Blue", "Orange", "Pink",
          "Light_Green", "Gray", "Brown", "Emerald", "Moss"]

DATA = """
37-10: Book of Combos 1; Book of Combos 2
37-0: Book of Combos 3; Book of Combos 4
37-4: Book of Combos 5
37-3: Organizer Guide
37-1: Pack Rat Guide
25-2: Potion; Mega Potion
25-6: Nutrients; Mega Nutrients; Cleanser; Air Philter; Mega Air Philter; Monster Fluid; Vivid Fluid; Brilliant Fluid; Dazzling Fluid
25-3: Antidote; Monster Broth
25-4: Immunizer; Dash Juice; Mega Dash Juice; Energy Drink; Dash Extract; Shroom Germ+; Rath Gleem
25-1: Demondrug; Mega Demondrug; Hot Drink; Tranquilizer; ElderDragonBlood; Black Blood
36-1: Might Pill; Ancient Potion; Gunpowder; Powercharm; Flame Sac; Inferno Sac; Conflagrant Sac
25-7: Armorskin; Mega Armorskin; Psychoserum
36-7: Adamant Pill; Armorcharm
25-0: Cool Drink; Pale Extract; Shroom Germ
36-0: Herbal Medicine; Lifecrystals; Lifepowder; Frost Sac; Freezer Sac
36-4: Max Potion; Paralysis Sac; Omniplegia Sac; Thunder Sac; Lightning Sac
36-10: Catalyst; Screamer
53-0: Mystery Charm
53-4: Shining Charm
53-1: Timeworn Charm
53-3: Enduring Charm
32-1: Powertalon; Rath Talon; Rath Ripper; Gigginox Claw; Gigginox Claw+; Gigginox Talon; Agnaktor Claw; Agnaktor Claw+; Agnaktor Talon; Volvidon Claw; Volvidon Claw+; Volvidon Talon
32-7: Armortalon; Anteka Antler; Sharpened Fang; Wroggi Fang; Barroth Claw; Barroth Claw+; Barroth Talon; Amber Tusks; Amber Tusks+; Hvy Amber Tusks; S.Barioth Claw+; S.Barioth Talon
4-1: Raw Meat; Hot Meat
4-5: Poisoned Meat
4-4: Tinged Meat
4-6: Drugged Meat; Chilled Meat
4-7: Rare Steak; Well-done Steak
4-10: Burnt Meat
4-8: Pink Liver
4-0: Ethnic Wyvrnmeat
41-4: Boomerang
39-0: Throwing Knife
39-5: Poison Knife
39-6: Sleep Knife
39-4: Paralysis Knife
39-1: Tranq Knife
2-0: Bomb Casing
2-8: Paintball
2-4: Flash Bomb; Fey Wyvern Gem; Uragaan Ruby
2-10: Sonic Bomb
9-4: Dung; Dung Bomb
9-7: Super-sized Dung; Fertile Mud
1-0: Smoke Bomb
1-5: Poison Smoke Bmb
1-2: Farcaster
2-1: Tranq Bomb; Rathalos Ruby
36-6: Oxygen Supply; Aqua Sac; Torrent Sac
23-0: Spider Web; Net
7-2: Trap Tool
22-2: Pitfall Trap
22-5: Shock Trap
18-4: Small Barrel
18-1: Large Barrel
3-4: Barrel Bomb S; Barrel Bomb S+
3-1: Barrel Bomb L; Barrel Bomb L+
3-3: Bounce Bomb; Bounce Bomb+
3-8: Felvine Bomb
29-10: Huskberry
29-0: Bone Husk S; Bone Husk L
27-0: Normal S Lv1; Normal S Lv2; Normal S Lv3; Pierce S Lv1; Pierce S Lv2; Pierce S Lv3; Pellet S Lv1; Pellet S Lv2; Pellet S Lv3; Crag S Lv1; Crag S Lv2; Crag S Lv3; Clust S Lv1; Clust S Lv2; Clust S Lv3; Slicing S
27-1: Flaming S; Dragon S; Tranq S; Demon S; WyvernFire
27-6: Water S; Sleep S Lv1; Sleep S Lv2
27-4: Thunder S; Para S Lv1; Para S Lv2
27-3: Freeze S; Sub S Lv1; Sub S Lv2; Exhaust S Lv1; Exhaust S Lv2; UW Ballista Ammo
27-2: Recov S Lv1; Recov S Lv2
27-5: Poison S Lv1; Poison S Lv2
27-8: Paint S
27-7: Armor S
43-0: Empty Phial
42-1: Power Coating
42-0: C.Range Coating
42-5: Poison Coating
42-4: Para Coating
42-6: Sleep Coating
42-3: Exhaust Coating
42-8: Paint Coating
5-10: Worm
5-8: Mega Fishing Fly
5-3: Frog
5-4: Whetfish Bait; Sushifish Bait; Goldenfish Bait
5-6: Tuna Bait
5-1: Burst Bait
17-10: Old Pickaxe
17-0: Iron Pickaxe
17-4: Mega Pickaxe
14-10: Old Bug Net
14-0: Bug Net
14-4: Mega Bug Net
49-6: Fishing Harpoon; Mega Harpoon
20-1: BBQ Spit
20-4: Double BBQ Spit
8-4: Whetstone
12-0: Binoculars
34-10: Garbage; Carbage
31-4: Field Horn
31-2: Health Horn
31-3: Antidote Horn
31-1: Demon Horn
31-7: Armor Horn
33-7: Honey; Rugged Pleura; Rugged Pleura+
33-1: Royal Honey; Rathalos Webbing
16-2: Herb; Ivy
16-3: Antidote Herb; Airweed
16-1: Fire Herb; Hot Pepper
16-6: Sleep Herb
16-0: Sap Plant
16-4: Felvine
16-8: Cactus Flower
13-3: Blue Mushroom
13-1: Nitroshroom; Dragon Toadstool
13-4: Parashroom; Bindshroom
13-5: Toadstool; Exciteshroom
19-8: Paintberry
19-1: Might Seed; Dragonfell Berry
19-7: Adamant Seed; Bumblepumpkin
19-10: Scatternut; Needleberry; Bomberry
19-3: Nulberry
24-10: Broken Shell; Black Pearl
24-0: Jumbo Pearl; Humspun Conch; S.Rathalos Shard; I.Lagi Scale+; I.Lagi Shard; Ceadeus Scale
28-10: Stone; Iron Ore; Lightcrystal; Fossil Piece
28-0: Earth Crystal; Meldspar Ore; Isisium; Armor Stone
28-3: Machalite Ore
28-2: Dragonite Ore
28-7: Pelagicite Ore; Lava Nugget; Firecell Stone
28-5: Carbalite Ore
28-1: Eltalite Ore; Firestone; Allfire Stone; Flintstone; Quality Flint
28-8: Fucium Ore; Bathycite Ore
28-6: Gracium; Ice Crystal; Frozen Glob
28-4: Antiseptic Stone; Wyverngold; Voltstone; High Voltstone
54-3: Armor Sphere
54-2: Armor Sphere+
54-7: Adv Armor Sphere
54-5: Hrd Armor Sphere
54-1: Hvy Armor Sphere
54-6: Tru Armor Sphere
6-4: Whetfish; Small Goldenfish
6-7: Sushifish; Glutton Tuna; Fish Finder
6-6: Sleepyfish; Blue Cutthroat
6-10: Pin Tuna; Popfish; Scatterfish
6-2: Burst Arowana; Wanchovy
6-5: Bomb Arowana
21-10: Insect Husk; Carpenterbug
21-3: Yambug; Bitterbug; Fulgurbug
21-0: Bughopper; Godbug; Flutterfly
21-1: Stinkhopper; Hercudrome
21-7: Snakebee Larva
21-4: Flashbug; Thunderbug; Rare Scarab; Bizzy Bees
21-2: Killer Beetle
21-5: King Scarab
21-8: Funky Pheromones
10-10: Bomb Sac; Abalone Piece; B.Diablos Ridge+; B.Diablos Chine; S.Zinogre Lash; S.Zin Dragnshell; Rhenoplos Scalp
36-5: Poison Sac; Toxin Sac
36-3: Sleep Sac; Coma Sac
11-4: Monster Bone S; Monster Bone M; Monster Bone L; Mystery Bone; Unknown Skull
11-0: Bone; Jumbo Bone; Stoutbone; Dragonbone Relic; Dragonbone Piece
11-6: Avian Stoutbone; G.Agnak Beak
11-7: Monster Bone+; King's Beak; Imperial Beak
11-8: Monster Keenbone
11-1: Monster Hardbone; Agnaktor Beak
11-10: Monster Slogbone; Rhenoplos Bone
11-3: Avian Finebone
32-0: Wyvern Fang; Wyvern Claw; Barioth Claw; Barioth Claw+; Barioth Talon; I.Lagi Horn+; I.Lagi Hardhorn; Lagombi Claw; Lagombi Claw+; Crooked Horn
2-6: Wyvern Stone; Luminous Organ
2-3: Lrg Wyvern Stone; Bird Wyvern Gem; Lagia Sapphire
55-3: Azure Dragongem; Azure Drgnsphire
44-3: Beautiful Scale; Mystic Narwhal
44-4: Shining Starfish; Stunning Quill; Moonlight Fang; Glittering Scale
44-0: Armorfish Morsel; Power Paddle; Curved Fang
44-7: Fine Pelt
44-2: Perfect Paddle
10-0: Saturnian; Fearsome Maw; Gobul Lantern; Gobul Lantern+; Gobul Beacon; I.Lagi Shocker+; I.Lagi D-Shocker; S.Rathalos Lash; Barioth Spike; Barioth Tail; Barioth Lash; Ceadeus Fur; Ceadeus Tail; Lagombi Ear; Lagombi Ear+; Lagombi Auricle; Lagom Plastron; Lagom Plastron+
52-0: Giant Skull; Queen Needle; Ancient Skin Oil
52-1: Atlantis Crab; Vermilion Scale
52-8: Flamboyant Quill
52-4: Eldest Saturnian; Queen's Spirit
52-3: Sea-King's Scale
26-2: Odd Egg
7-4: Saturnian Trap
25-5: BugMaker! Pro
38-0: Treasure Tracker
7-7: Spare Spear
32-4: Pittance Fang; Fortune Fang; Gold Needle; Bnahabra Spine; R.Ludroth Claw; R.Ludroth Claw+; R.Ludroth Talon; Crooked Hardhorn
40-4: Pirate Booty
26-10: Steel Egg
26-0: Silver Egg
26-4: Golden Egg
51-0: Port Gal (White); Kelbi Horn Objet; Poogie; Sandstone Plant; Prismshroom Lamp; Oceanic Fountain; Iron Figure; Model Sandskiff; Guildie (Red)
51-2: Port Gal (Green)
51-3: Port Gal (Blue)
51-4: Twstd Horn Objet; Eggie Poogie; Marshland Plant; Qurupeco Lamp; Bubbly Fountain; Machalite Figure; Model Airship; Guildie (Green); Prize Gold Sword; Golden Medallion
51-1: Port Gal (Red); MohranFang Objet; Rath Poogie; Snowflake Plant; Sirensea Lamp; Magma Fountain; Dragonite Figure; Model Poogieship; Guildie (Blue); Great Poogi
34-4: Incomplete Crown
34-1: Crown's Gemstone
34-7: Dazzling Crown
32-3: Kelbi Horn; B.Giggi Claw+; B.Giggi Talon; Indigo Tusks+; Hvy Indigo Tusks; Sturdy Fang+; Deific Fang
32-2: Blue Kelbi Horn
15-2: Warm Pelt; Slagtoth Hide+
15-7: High-qualty Pelt; Bullfango Pelt; Wroggi Hide; G.Wroggi Hide; G.Wroggi Piel; G.Wroggi Hide+; S.Barioth Pelt+; S.Barioth Fur; Supple Piel
33-6: Gargwa Feather
63-4: Bnahabra Shell; Bnaha Carapace; G.Rathian Cortex; Uragaan Shell; Uragaan Carapace; Uragaan Cortex
33-4: Bnahabra Wing; Bnahabra Cutwing
32-9: Altaroth Jaw
36-9: Altaroth Stomach; Prized Stomach; Quality Sac
10-7: Bullfango Head; Big Fin; Quality Fin; Giant Fin; G.Wroggi Brace; G.Wroggi Brace+; Barroth Ridge; Barroth Ridge+; Barroth Chine; Barroth Scalp; Barroth Crown; Barroth Tail; S.Barioth Tail; S.Barioth Lash
63-10: Rhenoplos Shell; Rheno Carapace; B.Diab Carapace; B.Diablos Cortex; S.Zin Cortex
15-0: Velvety Hide; Uncanny Hide; Uncanny Hide+; Barioth Pelt; Barioth Pelt+; Barioth Fur; I.Lagi Hide+; I.Lagi Piel; Ceadeus Hide; Lagombi Pelt; Lagombi Pelt+; Lagombi Fur; Zin Electrofur+; Zin Electrofur
15-3: Sharqskin; B.Giggi Hide+; B.Giggi Piel; Arzuros Pelt; Arzuros Pelt+
24-5: Jaggi Scale; Jaggi Scale+; P.Ludroth Scale+; P.Ludroth Shard; A.Lagi Shard; H.Jhen Shard; Alatreon Plate; Alatreon Mantle
15-5: Jaggi Hide; G.Jaggi Hide; G.Jaggi Hide+; Great Jaggi Piel; Plum Spongy Hide; Plum Spongy Piel; Gobul Hide; Gobul Hide+; Gobul Piel; A.Lagi Piel
32-5: Bird Wyvern Fang; G.Jaggi Claw; G.Jaggi Claw+; P.Ludroth Claw+; P.Ludroth Talon; A.Lagi Hardhorn; Alatreon Talon; Alatreon Ripper; Brkn Skypiercer; Skypiercer; Skyswayer
33-5: King's Frill; Imperial Frill
10-5: Great Jaggi Head; Gobul Fin; Gobul Fin+; Fine Gobul Fin; Gobul Spike; Gobul Spike+; Gobul Surspike; Venom Gland; Grim Venom Gland; Foul Venom Gland; A.Lagi D-Shocker; H.Jhen Allbrace; Alatreon Webbing; Alatreo Direwing; Alatreon Tail; Alatreo Diretail
15-6: Baggi Hide; G.Baggi Hide; G.Baggi Hide+; Great Baggi Piel; King's Crest; Imperial Crest; Lagiacrus Hide; Lagiacrus Hide+; G.Agnak Hide+; G.Agnak Piel
24-6: Baggi Scale; Baggi Scale+; Lagiacrus Scale; Lagiacrus Scale+; Lagiacrus Shard; Lagiacrus Plate
32-6: G.Baggi Claw; G.Baggi Claw+; J.Barroth Claw+; J.Barroth Talon; Lagiacrus Claw; Lagiacrus Claw+; Lagiacrus Talon; Lagiacrus Horn; Lagiacrus Horn+; G.Agnak Claw+; G.Agnak Talon
24-7: Wroggi Scale; Wroggi Scale+
24-9: Qurupeco Scale; Qurupeco Scale+; Qurupeco Shard
10-9: Qurupeco Feather; Lustrous Feather; Qurupeco Wing; Peco Fellwing; Vivid Feather
11-9: Strange Beak; Wonderful Beak; Alluring Beak
24-1: C.Peco Scale+; C.Peco Shard; Rathalos Scale; Rathalos Scale+; Rathalos Shard; Rathalos Plate; Uroktor Scale; Uroktor Scale+; Agnaktor Scale
10-1: C.Peco Wing; C.Peco Fellwing; Rathlos Fellwing; Rathalos Tail; Rathalos Lash; Rath Marrow; Rath Medulla; Diablos Medulla; Agnaktor Fin; Agnaktor Fin+; Fine Agnak Fin; Agnaktor Tail; Scalding Pleura+; Scorching Pleura; Volvi Rickrack
15-9: Hydro Hide; Hydro Hide+
10-4: Immature Sponge; Quality Sponge; Uragaan Jaw; Uragaan Jaw+; Uragaan Scute; Uragaan Scute+; Uragaan Marrow; R.Ludroth Tail; G.Rath Surspike; G.Ceadeus Fur
15-4: Spongy Hide; Spongy Hide+; Spongy Piel; R.Ludroth Crest; R.Ludroth Crest+; Chic Crest; G.Ceadeus Coat
24-4: R.Ludroth Scale; R.Ludroth Scale+; R.Ludroth Shard; G.Rathian Shard; Uragaan Scale; Uragaan Scale+; Uragaan Shard; G.Ceadeus Shard
63-7: Barroth Shell; Barroth Carapace; Barroth Cortex; S.Bari Carapace; S.Barioth Cortex
63-6: J.Barr Carapace; J.Barroth Cortex; G.Agnak Carapace; G.Agnak Cortex
10-6: J.Barroth Ridge+; J.Barroth Chine; J.Barroth Scalp; J.Barroth Crown; J.Barroth Tail; J.Barroth Lash; Shell Shocker; Shell Shocker+; Deathly Shocker; Lagiacrus Tail; Lagiacrus Flail; G.Agnak Fin+; Fine G.Agnak Fin; G.Agnak Tail; Dewy Pleura+; Drenched Pleura
11-5: Gobul Whisker; Gobul Kingwhiskr
24-2: Rathian Scale; Rathian Scale+; Rathian Shard; Rathian Plate
63-2: Rathian Shell; Rathian Carapace; Rathian Cortex
33-2: Rathian Webbing
10-2: Rathian Spike; Rathian Spike+; Rathian Surspike
55-2: Rathian Mantle
2-2: Rathian Ruby
24-8: P.Rathian Scale+; P.Rathian Shard
63-8: P.Rath Carapace; P.Rathian Cortex
63-1: Rathalos Shell; Rathlos Carapace; Rathalos Cortex; Agnaktor Shell; Agnak Carapace; Volvidon Shell; Volvi Carapace; Volvidon Cortex
55-1: Rathalos Mantle
24-3: A.Rath Scale+; A.Rathalos Shard; S.Uragaan Scale+; S.Uragaan Shard; Mohran Scale+
63-3: A.Rath Carapace; A.Rath Cortex; S.Urag Carapace; S.Uragaan Cortex; Mohran Carapace; Arzuros Shell; Arzuros Carapace; Arzuros Cortex
10-3: A.Rathalos Tail; A.Rathalos Lash; A.Rathalos Wing; S.Uragaan Maw; S.Uragaan Jaw+; S.Uragaan Scute; S.Uragaan Scute+; Mohran Brace+; Arzuros Brace; Arzuros Brace+; Arzuros Allbrace
63-0: S.Rath Cortex; Barioth Shell; Barioth Carapace; Barioth Cortex
15-1: Gigginox Hide; Gigginox Hide+; Gigginox Piel; Agnaktor Hide; Agnaktor Hide+; Agnaktor Piel
55-6: Lagiacrus Mantle
55-0: A.Lagi Dynamo
32-11: Diablos Fang; Twisted Horn; Majestic Horn; Stout Horn; Nibelsnarf Claw; Nibelsnarf Claw+; Nibelsnarf Talon
63-11: Diablos Shell; Diablos Carapace; Diablos Cortex; Nibelsnarf Shell; Nibel Carapace; Nibel Cortex
10-11: Diablos Ridge; Diablos Ridge+; Diablos Chine; Diablos Tailcase; Diablos Marrow; Nibelsnarf Scalp
32-10: Blackcurl Horn; Blackcurl Horn+; S.Zin Hardhorn; S.Zinogre Talon
55-4: Uragaan Pallium; Earth Dragongem; Earth Drgnsphire
15-13: Deviljho Hide; Deviljho Coat
24-13: Deviljho Scale; Deviljho Shard
32-13: Deviljho Fang; Vile Fang; Deviljho Talon; Deviljho Ripper
10-13: Deviljho Scalp; Deviljho Tail; Deviljho Flail
25-13: Deviljho Saliva
55-13: Deviljho Gem; Deviljho Crook
55-10: Deep Dragongem; Dark Dragongem; S.Zin Skymerald
63-5: H.Jhen Rockskin; Alatreon Scute; Alatreon Pallium
15-11: Nibelsnarf Hide; Nibelsnarf Hide+; Nibelsnarf Piel
63-12: Zinogre Carapace; Zinogre Cortex
10-12: Zinogre Shocker+; Zinogre Tail; Zinogre Lash; Zin D-Shocker
32-12: Zinogre Horn+; Zinogre Hardhorn; Zinogre Claw+; Zinogre Talon
2-12: Zinogre Jasper
55-12: Zin Skymerald
15-10: S.Zin Dragonhair
"""


def _norm(s):
    return " ".join(s.strip().lower().split())


def load():
    """nama (huruf kecil) -> (kategori ikon, warna)"""
    out = {}
    for line in DATA.strip().splitlines():
        key, names = line.split(":", 1)
        t, c = key.split("-")
        cat, col = TYPE_CAT[int(t)], COLORS[int(c)]
        for n in names.split(";"):
            if n.strip():
                out[_norm(n)] = (cat, col)
    return out


def key(s):
    """Kunci pencocokan nama: huruf kecil, tanpa spasi/tanda baca (kecuali +)."""
    import re
    return re.sub(r"[^a-z0-9+]", "", s.lower())


# Ejaan di daftar nama MH3U (typo bawaan game) yang berbeda dari ejaan di wiki: kunci wiki -> kunci daftar nama
ALIAS = {"druggedmeat": "durggedmeat", "sleepknife": "sleeknife", "draongs": "draongs", "dragons": "draongs",
         "sushifishbait": "shushifishbait", "garbage": "carbage", "comasac": "comasec",
         "avianstoutbone": "avianshoutbone", "monsterslogbone": "monsterslogbne",
         "lagomplastron": "lagombiplastron", "lagomplastron+": "lagombiplastron+",
         "prismshroomlamp": "primshroomlamp", "zinelectrofur": "zineletrofur", "zinelectrofur+": "zineletrofur+",
         "rathlosfellwing": "rathalosfellwing", "rathloscarapace": "rathaloscarapace",
         "hjhenrockskin": "hjhenrocksin"}
