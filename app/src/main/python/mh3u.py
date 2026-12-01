# -*- coding: utf-8 -*-
"""
mh3u.py - modul game MH3U (3DS, file userX 35328 byte, TIDAK terenkripsi, awal file 2C 00 00 00).
Dipakai mhu_server.py. Hanya mengimpor mh4u.py (untuk meminjam klasifikasi ikon), tidak sebaliknya.

Tata letak: zenny u32 pada 0x24, item box 1000 slot x [ID u16][JUMLAH u16] pada 0x18C (riset 3usavetools, fadillzzz).
Daftar nama bawaan (data 3usavetools, NAMES3_DATA) bernomor urut 0-1531. Dicek terhadap screenshot game:
ID yang tersimpan di save = nomor urut daftar itu + ID_SHIFT (item di game = NAMES3[ID - 1]).
Klasifikasi ikon di bawah tetap memakai nomor urut daftar (apa adanya); pergeseran hanya diterapkan
pada keluaran ke UI (names_ui / meta_ui), sehingga ID di UI = ID di file save.
"""
import collections, os, re, struct, zlib
from mh_common import *
import mh4u
import mh3u_icons
from mh4u import NAMES, AMMO_COL, BOOK_KIND, COAT_COL, classify, resolve

NAME = "MH3U"
SIZE = 35328
SLOTS = 1000
MAXID = 1531
BOX = 0x18C
ZOFF = 0x24
ID_SHIFT = 1  # ID di file = nomor urut NAMES3 + ID_SHIFT

# Nama item MH3U: ID = nomor urut (0-1531). Sumber: data/en/items.txt dari 3usavetools (teks asli game, termasuk singkatan/typo bawaan).
NAMES3_DATA = r""""0"	"--------"
"1"	"Book of Combos 1"
"2"	"Book of Combos 2"
"3"	"Book of Combos 3"
"4"	"Book of Combos 4"
"5"	"Book of Combos 5"
"6"	"Organizer Guide"
"7"	"Pack Rat Guide"
"8"	"Potion"
"9"	"Mega Potion"
"10"	"Nutrients"
"11"	"Mega Nutrients"
"12"	"Antidote"
"13"	"Immunizer"
"14"	"Dash Juice"
"15"	"Mega Dash Juice"
"16"	"Demondrug"
"17"	"Mega Demondrug"
"18"	"Might Pill"
"19"	"Armorskin"
"20"	"Mega Armorskin"
"21"	"Adamant Pill"
"22"	"Cool Drink"
"23"	"Hot Drink"
"24"	"Cleanser"
"25"	"Psychoserum"
"26"	"Herbal Medicine"
"27"	"Max Potion"
"28"	"Ancient Potion"
"29"	"Catalyst"
"30"	"Energy Drink"
"31"	"Air Philter"
"32"	"Mega Air Philter"
"33"	"Gunpowder"
"34"	"Lifecrystals"
"35"	"Lifepowder"
"36"	"Mystery Charm"
"37"	"Shining Charm"
"38"	"Timeworn Charm"
"39"	"Enduring Charm"
"40"	"Powercharm"
"41"	"Powertalon"
"42"	"Armorcharm"
"43"	"Armortalon"
"44"	"Tranquilizer"
"45"	"Raw Meat"
"46"	"Poisoned Meat"
"47"	"Tinged Meat"
"48"	"Durgged Meat"
"49"	"Rare Steak"
"50"	"Well-done Steak"
"51"	"Burnt Meat"
"52"	"Hot Meat"
"53"	"Chilled Meat"
"54"	"Pink Liver"
"55"	"Ethnic Wyvrnmeat"
"56"	"Boomerang"
"57"	"Throwing Knife"
"58"	"Poison Knife"
"59"	"Slee Knife"
"60"	"Paralysis Knife"
"61"	"Tranq Knife"
"62"	"Bomb Casing"
"63"	"Paintball"
"64"	"Flash Bomb"
"65"	"Sonic Bomb"
"66"	"Dung"
"67"	"Super-sized Dung"
"68"	"Fertile Mud"
"69"	"Dung Bomb"
"70"	"Smoke Bomb"
"71"	"Poison Smoke Bmb"
"72"	"Farcaster"
"73"	"Tranq Bomb"
"74"	"Oxygen Supply"
"75"	"Spider Web"
"76"	"Net"
"77"	"Trap Tool"
"78"	"Pitfall Trap"
"79"	"Shock Trap"
"80"	"Small Barrel"
"81"	"Large Barrel"
"82"	"Barrel Bomb S"
"83"	"Barrel Bomb S +"
"84"	"Barrel Bomb L"
"85"	"Barrel Bomb L +"
"86"	"Bounce Bomb"
"87"	"Bounce Bomb +"
"88"	"Felvine Bomb"
"89"	"Huskberry"
"90"	"Bone Husk S"
"91"	"Bone Husk L"
"92"	"Normal S Lv1"
"93"	"Normal S Lv2"
"94"	"NOrmal S Lv3"
"95"	"Pierce S Lv1"
"96"	"Pierce S Lv2"
"97"	"Pierce S Lv3"
"98"	"Pellet S Lv1"
"99"	"Pellet S Lv2"
"100"	"Pellet S Lv3"
"101"	"Crag S Lv1"
"102"	"Crag S Lv2"
"103"	"Crag S Lv3"
"104"	"Clust S Lv1"
"105"	"Clust S Lv2"
"106"	"Clust S Lv3"
"107"	"Flaming S"
"108"	"Water S"
"109"	"Thunder S"
"110"	"Freeze S"
"111"	"Draong S"
"112"	"Recov S Lv1"
"113"	"Recov S Lv2"
"114"	"Poison S Lv1"
"115"	"Poison S Lv2"
"116"	"Para S Lv1"
"117"	"Para S Lv2"
"118"	"Sleep S Lv1"
"119"	"Sleep S Lv2"
"120"	"Tranq S"
"121"	"Paint S"
"122"	"Demon S"
"123"	"DUMMY 1"
"124"	"Armor S"
"125"	"DUMMY 2"
"126"	"Sub S Lv1"
"127"	"Sub S Lv2"
"128"	"Exhaust S Lv1"
"129"	"Exhaust S Lv2"
"130"	"Slicing S"
"131"	"DUMMY 3"
"132"	"DUMMY 4"
"133"	"WyvernFire"
"134"	"UW Ballista Ammo"
"135"	"(No Coating)"
"136"	"Empty Phial"
"137"	"Power Coating"
"138"	"C. Range Coating"
"139"	"Poison Coating"
"140"	"Para Coating"
"141"	"Sleep Coating"
"142"	"Exhaust Coating"
"143"	"Paint Coating"
"144"	"DUMMY 5"
"145"	"Worm"
"146"	"DUMMY 6"
"147"	"Mega Fishing Fly"
"148"	"Frog"
"149"	"Whetfish Bait"
"150"	"Shushifish Bait"
"151"	"Tuna Bait"
"152"	"DUMMY 7"
"153"	"Goldenfish Bait"
"154"	"Burst Bait"
"155"	"DUMMY 8"
"156"	"Old Pickaxe"
"157"	"Iron Pickaxe"
"158"	"Mega Pickaxe"
"159"	"Old Bug Net"
"160"	"Bug Net"
"161"	"Mega Bug Net"
"162"	"Fishing Harpoon"
"163"	"Mega Harpoon"
"164"	"BBQ Spit"
"165"	"Double BBQ Spit"
"166"	"Whetstone"
"167"	"Binoculars"
"168"	"Carbage"
"169"	"Field Horn"
"170"	"Health Horn"
"171"	"Antidote Horn"
"172"	"Demon Horn"
"173"	"Armor Horn"
"174"	"Honey"
"175"	"Herb"
"176"	"Antidote Herb"
"177"	"Fire Herb"
"178"	"DUMMY 9"
"179"	"Ivy"
"180"	"Sleep Herb"
"181"	"Sap Plant"
"182"	"Felvine"
"183"	"Cactus Flower"
"184"	"Airweed"
"185"	"Hot Pepper"
"186"	"DUMMY 10"
"187"	"Blue Mushroom"
"188"	"Nitroshroom"
"189"	"Parashroom"
"190"	"Toadstool"
"191"	"Exciteshroom"
"192"	"DUMMY 11"
"193"	"Dragon Toadstool"
"194"	"Bindshroom"
"195"	"Paintberry"
"196"	"Might Seed"
"197"	"Adamant Seed"
"198"	"Dragonfell Berry"
"199"	"Scatternut"
"200"	"Needleberry"
"201"	"DUMMY 12"
"202"	"Bomberry"
"203"	"DUMMY 13"
"204"	"DUMMY 14"
"205"	"DUMMY 15"
"206"	"DUMMY 16"
"207"	"Nulberry"
"208"	"Bumblepumpkin"
"209"	"Broken Shell"
"210"	"Black Pearl"
"211"	"Jumbo Pearl"
"212"	"Stone"
"213"	"Iron Ore"
"214"	"Earth Crystal"
"215"	"Machalite Ore"
"216"	"Dragonite Ore"
"217"	"Pelagicite Ore"
"218"	"DUMMY 17"
"219"	"DUMMY 18"
"220"	"DUMMY 19"
"221"	"Carbalite Ore"
"222"	"Eltalite Ore"
"223"	"Fucium Ore"
"224"	"Meldspar Ore"
"225"	"Bathycite Ore"
"226"	"Lava Nugget"
"227"	"Firestone"
"228"	"Firecell Stone"
"229"	"Allfire Stone"
"230"	"Lightcrystal"
"231"	"Isisium"
"232"	"DUMMY 20"
"233"	"Gracium"
"234"	"Antiseptic Stone"
"235"	"Ice Crystal"
"236"	"Armor Stone"
"237"	"Armor Sphere"
"238"	"Armor Sphere +"
"239"	"Adv Armor Sphere"
"240"	"Hrd Armor Sphere"
"241"	"Hvy Armor Sphere"
"242"	"DUMMY 21"
"243"	"Tru Armor Sphere"
"244"	"Whetfish"
"245"	"Sushifish"
"246"	"Sleepyfish"
"247"	"Pin Tuna"
"248"	"Popfish"
"249"	"Scatterfish"
"250"	"Burst Arowana"
"251"	"Bomb Arowana"
"252"	"Glutton Tuna"
"253"	"Small Goldenfish"
"254"	"Wanchovy"
"255"	"DUMMY 22"
"256"	"Blue Cutthroat"
"257"	"Humspun Conch"
"258"	"DUMMY 23"
"259"	"Insect Husk"
"260"	"Yambug"
"261"	"Bughopper"
"262"	"DUMMY 215"
"263"	"Stinkhopper"
"264"	"Snakebee Larva"
"265"	"Godbug"
"266"	"Bitterbug"
"267"	"Flashbug"
"268"	"Thunderbug"
"269"	"Fulgurbug"
"270"	"Carpenterbug"
"271"	"Killer Beetle"
"272"	"Hercudrome"
"273"	"DUMMY 24"
"274"	"King Scarab"
"275"	"Rare Scarab"
"276"	"DUMMY 25"
"277"	"Flutterfly"
"278"	"DUMMY 26"
"279"	"Bomb Sac"
"280"	"Screamer"
"281"	"Poison Sac"
"282"	"Toxin Sac"
"283"	"DUMMY 27"
"284"	"Paralysis Sac"
"285"	"Omniplegia Sac"
"286"	"Sleep Sac"
"287"	"Coma Sec"
"288"	"Flame Sac"
"289"	"Inferno Sac"
"290"	"Conflagrant Sac"
"291"	"Aqua Sac"
"292"	"Torrent Sac"
"293"	"DUMMY 217"
"294"	"Thunder Sac"
"295"	"Lightning Sac"
"296"	"Frost Sac"
"297"	"Freezer Sac"
"298"	"Dash Extract"
"299"	"Pale Extract"
"300"	"Monster Bone S"
"301"	"Monster Bone M"
"302"	"Monster Bone L"
"303"	"Mystery Bone"
"304"	"Unknown Skull"
"305"	"Bone"
"306"	"Avian Shoutbone"
"307"	"DUMMY 218"
"308"	"Monster Bone +"
"309"	"Monster Keenbone"
"310"	"Monster hardbone"
"311"	"Monster slogbne"
"312"	"Avian Finebone"
"313"	"Jumbo Bone"
"314"	"Stoutbone"
"315"	"Dragonbone Relic"
"316"	"Wyvern Fang"
"317"	"Wyvern Claw"
"318"	"Wyvern Stone"
"319"	"Lrg Wyvern Stone"
"320"	"Bird Wyvern Gem"
"321"	"Fey Wyvern Gem"
"322"	"ElderDragonBlood"
"323"	"DUMMY 28"
"324"	"Azure Dragongem"
"325"	"Azure Drgnsphire"
"326"	"Beautiful Scale"
"327"	"Shining Starfish"
"328"	"Armorfish Morsel"
"329"	"Fine Pelt"
"330"	"Power Paddle"
"331"	"Curved Fang"
"332"	"Dragonbone Piece"
"333"	"Abalone Piece"
"334"	"Fossil Piece"
"335"	"Stunning Quill"
"336"	"Saturnian"
"337"	"Mystic Narwhal"
"338"	"Perfect Paddle"
"339"	"Moonlight Fang"
"340"	"Glittering Scale"
"341"	"Giant Skull"
"342"	"Atlantis Crab"
"343"	"Queen Needle"
"344"	"Ancient Skin Oil"
"345"	"Flamboyant Quill"
"346"	"Eldest Saturnian"
"347"	"Queen's Spirit"
"348"	"Vermilion Scale"
"349"	"Sea-King's Scale"
"350"	"Odd Egg"
"351"	"Saturnian Trap"
"352"	"BugMaker! Pro"
"353"	"Funky Pheromones"
"354"	"Shroom Germ"
"355"	"Shroom Germ +"
"356"	"Bizzy Bees"
"357"	"Fish Finder"
"358"	"Treasure Tracker"
"359"	"Spare Spear"
"360"	"Pittance Fang"
"361"	"Fortune Fang"
"362"	"Gold Needle"
"363"	"Wyverngold"
"364"	"Pirate Booty"
"365"	"Steel Egg"
"366"	"Silver Egg"
"367"	"Golden Egg"
"368"	"Kelbi Horn Objet"
"369"	"Twstd Horn Objet"
"370"	"MohranFang Objet"
"371"	"Poogie"
"372"	"Eggie Poogie"
"373"	"Rath Poogie"
"374"	"Sandstone Plant"
"375"	"Marshland Plant"
"376"	"Snowflake Plant"
"377"	"Primshroom Lamp"
"378"	"Qurupeco Lamp"
"379"	"Sirensea Lamp"
"380"	"Oceanic Fountain"
"381"	"Bubbly Fountain"
"382"	"Magma Fountain"
"383"	"Iron Figure"
"384"	"Machalite Figure"
"385"	"Dragonite Figure"
"386"	"Model Sandskiff"
"387"	"Model Airship"
"388"	"Model Poogieship"
"389"	"Guildie (Red)"
"390"	"Guildie (Green)"
"391"	"Guildie (Blue)"
"392"	"Great Poogi"
"393"	"Incomplete Crown"
"394"	"Crown's Gemstone"
"395"	"Dazzling Crown"
"396"	"Prize Gold Sword"
"397"	"Golden Medallion"
"398"	"Kelbi Horn"
"399"	"Blue Kelbi Horn"
"400"	"Warm Pelt"
"401"	"High-qualty Pelt"
"402"	"Gargwa Feather"
"403"	"DUMMY 29"
"404"	"DUMMY 30"
"405"	"Anteka Antler"
"406"	"DUMMY 31"
"407"	"Bnahabra Shell"
"408"	"DUMMY 32"
"409"	"Bnaha Carapace"
"410"	"Bnahabra Wing"
"411"	"DUMMY 33"
"412"	"Bnahabra Cutwing"
"413"	"Bnahabra Spine"
"414"	"Altaroth Jaw"
"415"	"DUMMY 34"
"416"	"Altaroth Stomach"
"417"	"Prized Stomach"
"418"	"Quality Sac"
"419"	"Bullfango Pelt"
"420"	"DUMMY 35"
"421"	"Bullfango Head"
"422"	"Monster Fluid"
"423"	"Monster Broth"
"424"	"Rhenoplos Shell"
"425"	"Rhenoplos Bone"
"426"	"Rhenoplos Scalp"
"427"	"DUMMY 36"
"428"	"Rheno Carapace"
"429"	"DUMMY 219"
"430"	"Slagtoth Hide+"
"431"	"DUMMY 37"
"432"	"Big Fin"
"433"	"DUMMY 38"
"434"	"Quality Fin"
"435"	"Giant Fin"
"436"	"Sharpened Fang"
"437"	"Velvety Hide"
"438"	"Sharqskin"
"439"	"Jaggi Scale"
"440"	"Jaggi Scale +"
"441"	"DUMMY 39"
"442"	"Jaggi Hide"
"443"	"DUMMY 40"
"444"	"DUMMY 41"
"445"	"Bird Wyvern Fang"
"446"	"G. Jaggi Hide"
"447"	"G. Jaggi Hide +"
"448"	"Great Jaggi Piel"
"449"	"G. Jaggi Claw"
"450"	"G. Jaggi Claw +"
"451"	"DUMMY 42"
"452"	"King's Frill"
"453"	"Imperial Frill"
"454"	"Great Jaggi Head"
"455"	"DUMMY 43"
"456"	"Baggi Hide"
"457"	"Baggi Scale"
"458"	"Baggi Scale +"
"459"	"DUMMY 44"
"460"	"G. Baggi Hide"
"461"	"G. Baggi Hide +"
"462"	"Great Baggi Piel"
"463"	"G. Baggi Claw"
"464"	"G. Baggi Claw +"
"465"	"DUMMY 45"
"466"	"King's Crest"
"467"	"Imperial Crest"
"468"	"Wroggi Scale"
"469"	"Wroggi Scale +"
"470"	"DUMMY 46"
"471"	"Wroggi Hide"
"472"	"Wroggi Fang"
"473"	"G. Wroggi Hide"
"474"	"G. Wroggi Piel"
"475"	"G. Wroggi Hide +"
"476"	"G. Wroggi Brace"
"477"	"DUMMY 47"
"478"	"G. Wroggi Brace +"
"479"	"King's Beak"
"480"	"Imperial Beak"
"481"	"Qurupeco Scale"
"482"	"Qurupeco Scale +"
"483"	"Qurupeco Shard"
"484"	"Qurupeco Feather"
"485"	"Lustrous Feather"
"486"	"Qurupeco Wing"
"487"	"Peco Fellwing"
"488"	"Vivid Fellwing"
"489"	"Strange Beak"
"490"	"Wonderful Beak"
"491"	"Alluring Beak"
"492"	"Flintstone"
"493"	"Quality Flint"
"494"	"C. Peco Scale +"
"495"	"C. Peco Shard"
"496"	"C. Peco Wing"
"497"	"C. Peco Fellwing"
"498"	"Voltstone"
"499"	"High Voltstone"
"500"	"Hydro Hide"
"501"	"Hydro Hide +"
"502"	"DUMMY 48"
"503"	"Immature Sponge"
"504"	"Quality Sponge"
"505"	"Spongy Hide"
"506"	"Spongy Hide +"
"507"	"Spongy Piel"
"508"	"R. Ludroth Scale"
"509"	"R. Ludroth Scale +"
"510"	"R. Ludroth Shard"
"511"	"R. Ludroth Claw"
"512"	"R. Ludroth Claw +"
"513"	"R. Ludroth Talon"
"514"	"R. Ludroth Crest"
"515"	"R. Ludroth Crest +"
"516"	"Chic Crest"
"517"	"R. Ludroth Tail"
"518"	"Plum Spongy Hide"
"519"	"Plum Spongy Piel"
"520"	"P. Ludroth Scale +"
"521"	"P. Ludroth Shard"
"522"	"P. Ludroth Claw +"
"523"	"P. Ludroth Talon"
"524"	"Barroth Shell"
"525"	"Barroth Carapace"
"526"	"Barroth Cortex"
"527"	"Barroth Ridge"
"528"	"Barroth Ridge +"
"529"	"Barroth Chine"
"530"	"Barroth Claw"
"531"	"Barroth Claw +"
"532"	"Barroth Talon"
"533"	"Barroth Scalp"
"534"	"Barroth Crown"
"535"	"Barroth Tail"
"536"	"J. Barr Carapace"
"537"	"J. Barroth Cortex"
"538"	"J. Barroth Ridge +"
"539"	"J. Barroth Chine"
"540"	"J. Barroth Claw +"
"541"	"J. Barroth Talon"
"542"	"J. Barroth Scale"
"543"	"J. Barroth Crown"
"544"	"J. Barroth Tail"
"545"	"J. Barroth Lash"
"546"	"Frozen Glob"
"547"	"DUMMY 49"
"548"	"Gobul Hide"
"549"	"Gobul Hide +"
"550"	"Gobul Piel"
"551"	"Gobul Fin"
"552"	"Gobul Fin +"
"553"	"Fine Gobul Fin"
"554"	"Gobul Spike"
"555"	"Gobul Spike +"
"556"	"Gobul Surspike"
"557"	"Gobul Whisker"
"558"	"Gobul Kingwhiskr"
"559"	"Gobul Lantern"
"560"	"Gobul Lantern +"
"561"	"Gobul Beacon"
"562"	"Rathian Scale"
"563"	"Rathian Scale +"
"564"	"Rathian Shard"
"565"	"Rathian Shell"
"566"	"Rathian Carapace"
"567"	"Rathian Cortex"
"568"	"Rathian Webbing"
"569"	"Rathian Spike"
"570"	"Rathian Spike +"
"571"	"Rathian Surspike"
"572"	"Rathian Plate"
"573"	"Rathian Mantle"
"574"	"Rathian Ruby"
"575"	"DUMMY 50"
"576"	"P. Rathian Scale +"
"577"	"P. Rathian Shard"
"578"	"P. Rath Carapace"
"579"	"P. Rathian Cortex"
"580"	"G. Rathian Shard"
"581"	"G. Rathian Cortex"
"582"	"G. Rath Surspike"
"583"	"Rathalos Scale"
"584"	"Rathalos Scale +"
"585"	"Rathalos Shard"
"586"	"Rathalos Shell"
"587"	"Rathalos Carapace"
"588"	"Rathalos Cortex"
"589"	"Rathalos Webbing"
"590"	"Rathalos Fellwing"
"591"	"Rathalos Tail"
"592"	"Rathalos Lash"
"593"	"Rathalos Plate"
"594"	"Rathalos Mantle"
"595"	"Rathalos Ruby"
"596"	"Rath Talon"
"597"	"Rath Ripper"
"598"	"Rath Marrow"
"599"	"Rath Medulla"
"600"	"Rath Gleem"
"601"	"A. Rath Scale +"
"602"	"A. Rathalos Shard"
"603"	"A. Rath Carapace"
"604"	"A. Rath Cortex"
"605"	"A. Rathalos Tail"
"606"	"A. Rathalos Lash"
"607"	"A. Rathalos Wing"
"608"	"S. Rathalos Shard"
"609"	"S. Rath Cortex"
"610"	"S. Rathalos Lash"
"611"	"DUMMY 215"
"612"	"DUMMY 51"
"613"	"DUMMY 52"
"614"	"Gigginox Hide"
"615"	"Gigginox Hide +"
"616"	"Gigginox Piel"
"617"	"Uncanny Hide"
"618"	"Uncanny Hide +"
"619"	"Gigginox Claw"
"620"	"Gigginox Claw +"
"621"	"Gigginox Talon"
"622"	"DUMMY 53"
"623"	"DUMMY 54"
"624"	"Fearsome Maw"
"625"	"Venom Gland"
"626"	"Grim Venom Gland"
"627"	"Foul Venom Gland"
"628"	"B. Giggi Hide +"
"629"	"B. Giggi Piel"
"630"	"B. Giggi Claw +"
"631"	"B. Giggi Talon"
"632"	"Lagiacrus Scale"
"633"	"Lagiacrus Scale +"
"634"	"Lagiacrus Shard"
"635"	"Shell Shocker"
"636"	"Shell Shocker +"
"637"	"Deathly Shocker"
"638"	"Lagiacrus Hide"
"639"	"Lagiacrus Hide +"
"640"	"Lagiacrus Claw"
"641"	"Lagiacrus Claw +"
"642"	"Lagiacrus Talon"
"643"	"Lagiacrus Talon"
"644"	"Lagiacrus Flail"
"645"	"Lagiacrus Horn"
"646"	"Lagiacrus Horn +"
"647"	"Lagia Sapphire"
"648"	"Lagiacrus Mantle"
"649"	"Lagiacrus Plate"
"650"	"I. Lagi Scale +"
"651"	"I. Lagi Shard"
"652"	"I. Lagi Shocker +"
"653"	"I. Lagi D-Shocker"
"654"	"I. Lagi Hide +"
"655"	"I. Lagi Piel"
"656"	"DUMMY 55"
"657"	"DUMMY 56"
"658"	"DUMMY 57"
"659"	"DUMMY 58"
"660"	"I. Lagi Horn +"
"661"	"I. Lagi Hardhorn"
"662"	"DUMMY 59"
"663"	"DUMMY 60"
"664"	"DUMMY 61"
"665"	"A. Lagi Shard"
"666"	"A. Lagi D-Shocker"
"667"	"A. Lagi Piel"
"668"	"DUMMY 62"
"669"	"DUMMY 63"
"670"	"A. Lagi Hardhorn"
"671"	"A. Lagi Dynamo"
"672"	"Barioth Shell"
"673"	"Barioth Carapace"
"674"	"Barioth Cortex"
"675"	"Barioth Pelt"
"676"	"Barioth Pelt +"
"677"	"Barioth Fur"
"678"	"Barioth Claw"
"679"	"Barioth Claw +"
"680"	"Barioth Talon"
"681"	"Barioth Spike"
"682"	"DUMMY 64"
"683"	"Barioth Tail"
"684"	"Barioth Lash"
"685"	"Amber Tusks"
"686"	"Amber Tusks +"
"687"	"Hvy Amber Tusks"
"688"	"S. Bari Carapace"
"689"	"S. Barioth Cortex"
"690"	"S. Barioth Pelt +"
"691"	"S. Barioth Fur"
"692"	"S. Barioth Claw +"
"693"	"S. Barioth Talon"
"694"	"S. Barioth Tail"
"695"	"S. Barioth Lash"
"696"	"Indigo Tusks +"
"697"	"Hvy Indigo Tusks"
"698"	"Rugged Pleura"
"699"	"Rugged Pleura +"
"700"	"Diablos Shell"
"701"	"Diablos Carapace"
"702"	"Diablos Cortex"
"703"	"Diablos Ridge"
"704"	"Diablos Ridge +"
"705"	"Diablos Chine"
"706"	"Diablos Tailcase"
"707"	"DUMMY 65"
"708"	"Diablos Fang"
"709"	"Twisted Horn"
"710"	"Majestic Horn"
"711"	"Stout Horn"
"712"	"Diablos Marrow"
"713"	"Diablos Medulla"
"714"	"B. Diab Carapace"
"715"	"B. Diablos Cortex"
"716"	"B. Diablos Ridge +"
"717"	"B. Diablos Chine"
"718"	"DUMMY 66"
"719"	"DUMMY 67"
"720"	"Blackcurl Horn"
"721"	"Blackcurl Horn +"
"722"	"Uragaan Scale"
"723"	"Uragaan Scale +"
"724"	"Uragaan Shard"
"725"	"Uragaan Shell"
"726"	"Uragaan Carapace"
"727"	"Uragaan Cortex"
"728"	"Uragaan Jaw"
"729"	"Uragaan Jaw +"
"730"	"Uragaan Scute"
"731"	"Uragaan Scute +"
"732"	"Uragaan Marrow"
"733"	"Uragaan Ruby"
"734"	"Uragaan Pallium"
"735"	"S. Uragaan Scale +"
"736"	"S. Uragaan Shard"
"737"	"S. Urag Carapace"
"738"	"S. Uragaan Cortex"
"739"	"S. Uragaan Maw"
"740"	"S. Uragaan Jaw +"
"741"	"S. Uragaan Scute"
"742"	"S. Uragaan Scute +"
"743"	"Uroktor Scale"
"744"	"Uragaan Scale +"
"745"	"Supple Piel"
"746"	"Agnaktor Scale"
"747"	"DUMMY 68"
"748"	"Agnaktor Shell"
"749"	"Agnak Carapace"
"750"	"Agnaktor Hide"
"751"	"Agnaktor Hide +"
"752"	"Agnaktor Piel"
"753"	"Agnaktor Claw"
"754"	"Agnaktor Claw +"
"755"	"Agnaktor Talon"
"756"	"Agnaktor Fin"
"757"	"Agnaktor Fin +"
"758"	"Fine Agnak Fin"
"759"	"Agnaktor Beak"
"760"	"DUMMY 69"
"761"	"Agnaktor Tail"
"762"	"DUMMY 70"
"763"	"Scalding Pleura +"
"764"	"Scorching Pleura"
"765"	"G. Agnak Carapace"
"766"	"G. Agnak Cortex"
"767"	"G. Agnak Hide +"
"768"	"G. Agnak Piel"
"769"	"G. Agnak Claw +"
"770"	"G. Agnak Talon"
"771"	"G. Agnak Fin +"
"772"	"Fine G. Agnak Fin"
"773"	"G. Agnak Beak"
"774"	"DUMMY 71"
"775"	"G. Agnak Tail"
"776"	"DUMMY 72"
"777"	"Dewy Pleura +"
"778"	"Drenched Pleura"
"779"	"Ceadeus Scale"
"780"	"Ceadeus Hide"
"781"	"Ceadeus Fur"
"782"	"Ceadeus Tail"
"783"	"Crooked Horn"
"784"	"Luminous Organ"
"785"	"Deep Dragongem"
"786"	"G. Ceadeus Shard"
"787"	"G. Ceadeus Coat"
"788"	"G. Ceadeus Fur"
"789"	"DUMMY 73"
"790"	"Crooked Hardhorn"
"791"	"DUMMY 74"
"792"	"Dark Dragongem"
"793"	"DUMMY 75"
"794"	"Mohran Scale +"
"795"	"DUMMY 76"
"796"	"Mohran Carapace"
"797"	"DUMMY 77"
"798"	"Mohran Brace +"
"799"	"DUMMY 209"
"800"	"Sturdy Fang +"
"801"	"Earth Dragongem"
"802"	"DUMMY 78"
"803"	"H. Jhen Shard"
"804"	"DUMMY 79"
"805"	"H. Jhen Rocksin"
"806"	"DUMMY 80"
"807"	"H. Jhen Allbrace"
"808"	"DUMMY 81"
"809"	"Deific Fang"
"810"	"Earth Drgnsphire"
"811"	"Deviljho Scale"
"812"	"Deviljho Shard"
"813"	"Deviljho Hide"
"814"	"Deviljho Coat"
"815"	"Deviljho Fang"
"816"	"Vile Fang"
"817"	"Deviljho Talon"
"818"	"Deviljho Ripper"
"819"	"Deviljho Scale"
"820"	"DUMMY 82"
"821"	"Deviljho Tail"
"822"	"Deviljho Flail"
"823"	"Deviljho Saliva"
"824"	"Black Blood"
"825"	"Deviljho Gem"
"826"	"Deviljho Crook"
"827"	"Alatreon Scute"
"828"	"Alatreon Pallium"
"829"	"Alatreon Plate"
"830"	"Alatreon Mantle"
"831"	"Alatreon Talon"
"832"	"Alatreon Ripper"
"833"	"Alatreon Webbing"
"834"	"Alatreo Direwing"
"835"	"Alatreon Tail"
"836"	"Alatreo Diretail"
"837"	"Brkn Skypiercer"
"838"	"DUMMY 83"
"839"	"Skypiercer"
"840"	"Skyswayer"
"841"	"Arzuros Pelt"
"842"	"Arzuros Pelt +"
"843"	"DUMMY 84"
"844"	"Arzuros Shell"
"845"	"Arzuros Carapace"
"846"	"Arzuros Cortex"
"847"	"Arzuros Brace"
"848"	"Arzuros Brace +"
"849"	"Arzuros Allbrace"
"850"	"Lagombi Pelt"
"851"	"Lagombi Pelt +"
"852"	"Lagombi Fur"
"853"	"Lagombi Ear"
"854"	"Lagombi Ear +"
"855"	"Lagombi Auricle"
"856"	"Lagombi Plastron"
"857"	"Lagombi Plastron +"
"858"	"DUMMY 85"
"859"	"Lagombi Claw"
"860"	"Lagombi Claw +"
"861"	"DUMMY 86"
"862"	"Volvidon Shell"
"863"	"Volvi Carapace"
"864"	"Volvidon Cortex"
"865"	"Volvidon Claw"
"866"	"Volvidon Claw +"
"867"	"Volvidon Talon"
"868"	"Volvi Rickrack"
"869"	"DUMMY 87"
"870"	"Nibelsnarf Shell"
"871"	"Nibel Carapace"
"872"	"Nibel Cortex"
"873"	"Nibelsnarf Hide"
"874"	"Nibelsnarf Hide +"
"875"	"Nibelsnarf Piel"
"876"	"Nibelsnarf Claw"
"877"	"Nibelsnarf Claw +"
"878"	"Nibelsnarf Talon"
"879"	"Nibelsnarf Scalp"
"880"	"DUMMY 88"
"881"	"Vivid Fluid"
"882"	"Brilliant Fluid"
"883"	"Dazzling Fluid"
"884"	"DUMMY 89"
"885"	"Zinogre Carapace"
"886"	"Zinogre Cortex"
"887"	"DUMMY 90"
"888"	"Zinogre Shocker +"
"889"	"Zin Eletrofur +"
"890"	"DUMMY 91"
"891"	"Zinogre Horn +"
"892"	"Zinogre Hardhorn"
"893"	"DUMMY 92"
"894"	"Zinogre Claw +"
"895"	"Zinogre Talon"
"896"	"Zinogre Tail"
"897"	"Zinogre Lash"
"898"	"DUMMY 94"
"899"	"Zin Eletrofur"
"900"	"Zin D-Shocker"
"901"	"DUMMY 208"
"902"	"Zinogre Jasper"
"903"	"Zin Skymerald"
"904"	"S. Zin Cortex"
"905"	"S. Zin Dragonhair"
"906"	"S. Zin Hardhorn"
"907"	"S. Zinogre Talon"
"908"	"S. Zinogre Lash"
"909"	"S. Zin Dragnshell"
"910"	"S. Zin Skymerald"
"911"	"Nargacuga Scale +"
"912"	"Nargacuga Shard"
"913"	"Nargacuga Mantle"
"914"	"DUMMY 95"
"915"	"Nargacuga Fur"
"916"	"Nargacuga Tail"
"917"	"Nargacuga Lash"
"918"	"Narga Tailspike"
"919"	"Narga Tailspear"
"920"	"DUMMY 96"
"921"	"Narga Razor +"
"922"	"Nargacuga Fang +"
"923"	"Hvy Narga Fang"
"924"	"Narga Medulla"
"925"	"DUMMY 97"
"926"	"G. Narga Shard"
"927"	"DUMMY 98"
"928"	"G. Narga Dapples"
"929"	"DUMMY 99"
"930"	"G. Narga Razor +"
"931"	"DUMMY 100"
"932"	"Hvy G. Narga Fang"
"933"	"L. Narga Shard"
"934"	"L. Narha Dapples"
"935"	"L. Narga Razor"
"936"	"Hvy L. Narga Fang"
"937"	"Duramboros Shell"
"938"	"Duram Carapace"
"939"	"Duram Cortex"
"940"	"Duram Mossplate"
"941"	"Hard Mossplate"
"942"	"Heavy Mossplate"
"943"	"Duramboros Hump"
"944"	"Marbled Hump"
"945"	"Duram Tailcase"
"946"	"Duram Tailcase +"
"947"	"Duram Hardtail"
"948"	"Duramboros Horn"
"949"	"Duramboros Horn +"
"950"	"Duram Hardhorn"
"951"	"Duram Tailbone"
"952"	"Duram Sacrum"
"953"	"Durambolite"
"954"	"R. Duram Shell"
"955"	"R. Duram Plate"
"956"	"DUMMY 101"
"957"	"R. Duram Hardtail"
"958"	"DUMMY 102"
"959"	"DUMMY 103"
"960"	"Lrg Lobstershell"
"961"	"DUMMY 105"
"962"	"Plesioth Fang +"
"963"	"Hvy Plesio Fang"
"964"	"Plesioth Scale +"
"965"	"Plesioth Shard"
"966"	"Plesioth Fin +"
"967"	"Fine Plesio Fin"
"968"	"DUMMY 105"
"969"	"G. Plesio Shard"
"970"	"DUMMY 107"
"971"	"Fine G. Plesi Fin"
"972"	"Brach Carapace"
"973"	"Brach Cortex"
"974"	"Brach Ebonshell"
"975"	"Brach Ebonshell +"
"976"	"DUMMY 108"
"977"	"DUMMY 109"
"978"	"Brach Scalp"
"979"	"Brach Scalp +"
"980"	"Mystery Slime"
"981"	"Glowing Slime"
"982"	"Brach Pounder"
"983"	"Brach Pounder +"
"984"	"Brachydios Tail"
"985"	"DUMMY 110"
"986"	"Brachydios Gem"
"987"	"Brach Pallium"
"988"	"Miralis Scale"
"989"	"Miralis Fireback"
"990"	"Miralis Fireclaw"
"991"	"DUMMY 111"
"992"	"DUMMY 112"
"993"	"Miralis Evil Eye"
"994"	"DUMMY 113"
"995"	"Miralis Hellwing"
"996"	"DUMMY 114"
"997"	"DUMMY 115"
"998"	"Miralis Smelter"
"999"	"Immortal Heart"
"1000"	"DUMMY 116"
"1001"	"Gushing Magma"
"1002"	"Dire Dragongem"
"1003"	"Rustshard"
"1004"	"Ancient Shard"
"1005"	"Rusted Fragment"
"1006"	"Large Fragment"
"1007"	"Slender Fragment"
"1008"	"Long Fragment"
"1009"	"Map"
"1010"	"First-aid Med"
"1011"	"Ration"
"1012"	"DUMMY"
"1013"	"Mini Whetstone"
"1014"	"EZ Shock Trap"
"1015"	"EZ Flash Bomb"
"1016"	"EZ Sonic Bomb"
"1017"	"EZ Max Potion"
"1018"	"EZ Pitfall Trap"
"1019"	"Mini Oxy Supply"
"1020"	"EZ Barrel Bomb L"
"1021"	"Ballista Ammo"
"1022"	"Ballista Binder"
"1023"	"DUMMY 117"
"1024"	"Cannon Ammo"
"1025"	"Anti-dragon Bomb"
"1026"	"Torch"
"1027"	"Paw Pass Ticket"
"1028"	"Royal Honey"
"1029"	"Unique Mushroom"
"1030"	"Choice Mushroom"
"1031"	"Ripened Mushroom"
"1032"	"Great Shroom"
"1033"	"Super Sprout"
"1034"	"DUMMY 118"
"1035"	"DUMMY 119"
"1036"	"Silverfish"
"1037"	"DUMMY 120"
"1038"	"DUMMY 121"
"1039"	"Goldenfish"
"1040"	"Royal Rhino"
"1041"	"Divine Rhino"
"1042"	"Silver Cricket"
"1043"	"Gold Cricket"
"1044"	"Auristone Piece"
"1045"	"Auristone Chunk"
"1046"	"Balmstone Piece"
"1047"	"Balmstone Chunk"
"1048"	"Crystal Bone"
"1049"	"Golden Bone"
"1050"	"Bloodstone"
"1051"	"Deep Bloodstone"
"1052"	"Coal"
"1053"	"Volatile Coal"
"1054"	"Wyvern Egg"
"1055"	"Herbivore Egg"
"1056"	"Gargwa Egg"
"1057"	"Gold Gargwa Egg"
"1058"	"DUMMY 206"
"1059"	"Powderstone"
"1060"	"Gargwa Guano"
"1061"	"White Liver"
"1062"	"Slagtoth Oil"
"1063"	"Popo Tongue"
"1064"	"Secret Stash"
"1065"	"Round Acorn"
"1066"	"Fine Stomach"
"1067"	"Luminous Stomach"
"1068"	"Giggi Extract"
"1069"	"Monster Guts"
"1070"	"Red Coral Stone"
"1071"	"Wyvern Tear"
"1072"	"Lrg Wyvern Tear"
"1073"	"Beast Tear"
"1074"	"Lrg Beast Tear"
"1075"	"Bird Coin"
"1076"	"DUMMY 122"
"1077"	"DUMMY 123"
"1078"	"DUMMY 124"
"1079"	"DUMMY 125"
"1080"	"DUMMY 126"
"1081"	"DUMMY 127"
"1082"	"Leviathan Coin"
"1083"	"DUMMY 128"
"1084"	"DUMMY 129"
"1085"	"DUMMY 130"
"1086"	"DUMMY 131"
"1087"	"DUMMY 214"
"1088"	"Pinnacle Coin"
"1089"	"Hunter King Coin"
"1090"	"Voucher"
"1091"	"Gourmet Voucher"
"1092"	"Sharq Ticket"
"1093"	"DUMMY 132"
"1094"	"DUMMY 133"
"1095"	"Thunderclap Diploma"
"1096"	"DUMMY"
"1097"	"DUMMY"
"1098"	"DUMMY 134"
"1099"	"Shadowed Edge"
"1100"	"Medal Voucher L"
"1101"	"Lion's Claw"
"1102"	"Conqueror's Seal"
"1103"	"DUMMY 135"
"1104"	"Commendation"
"1105"	"DMMY 136"
"1106"	"Pawprint Stamp"
"1107"	"Aquaglow Jewel"
"1108"	"Sunspire Jewel"
"1109"	"Bloodrun Jewel"
"1110"	"Lazurite Jewel"
"1111"	"Paralysis Jwl 1"
"1112"	"Paralysis Jwl 2"
"1113"	"Pep Jewel 1"
"1114"	"Pep Jewel 2"
"1115"	"Steadfast Jwl 1"
"1116"	"Standfast Jwl 1"
"1117"	"Antidote Jewel 1"
"1118"	"Antidote Jewel 2"
"1119"	"Tracker Jewel 1"
"1120"	"Trekker Jewel 1"
"1121"	"Ninja Jewel 1"
"1122"	"Vitality Jewel 1"
"1123"	"Recovery Jewel 1"
"1124"	"Recovery Jewel 2"
"1125"	"Razor Jewel 1"
"1126"	"Razor Jewel 3"
"1127"	"Handicraft Jwl 2"
"1128"	"Handicarft Jwl 3"
"1129"	"Fencer Jewel 1"
"1130"	"Fencer Jewel 3"
"1131"	"Expert Jewel 1"
"1132"	"Expert Jewel 2"
"1133"	"Expert Jewel 3"
"1134"	"Grinder Jewel 1"
"1135"	"Ironwall Jewel 1"
"1136"	"Ironwall Jewel 2"
"1137"	"Shield Jewel 1"
"1138"	"Shield Jewel 2"
"1139"	"Quickload Jwl 1"
"1140"	"Quickload Jwl 2"
"1141"	"Absorber Jewel 1"
"1142"	"Absorber Jewel 3"
"1143"	"Forceshot Jwl 1"
"1144"	"Forceshot Jwl 3"
"1145"	"Pierce Jewel 1"
"1146"	"Pierce Jewel 3"
"1147"	"Pellet Jewel 1"
"1148"	"Pellet Jewel 3"
"1149"	"ShotPlus Jewel 1"
"1150"	"ShotPlus Jewel 2"
"1151"	"PiercePlus Jwl 1"
"1152"	"DUMMY 137"
"1153"	"PelletPlus Jwl 1"
"1154"	"CragPlus Jewel 1"
"1155"	"ClustPlus Jwl 1"
"1156"	"Disabler Jewel 1"
"1157"	"Disabler Jewel 2"
"1158"	"Element Jewel 1"
"1159"	"Element Jewel 3"
"1160"	"Bombardier Jwl 1"
"1161"	"DUMMY 138"
"1162"	"Hungerless Jwl 1"
"1163"	"Metabolism Jwl 1"
"1164"	"Attack Jewel 1"
"1165"	"Attack Jewel 2"
"1166"	"Attack Jewel 3"
"1167"	"Defense Jewel 1"
"1168"	"Defense Jewel 2"
"1169"	"Protection Jwl 1"
"1170"	"Asylum Jewel 1"
"1171"	"Earplug Jewel 1"
"1172"	"Earplug Jewel 3"
"1173"	"Alarm Jewel 1"
"1174"	"Friendship Jwl 1"
"1175"	"Friendship Jwl 2"
"1176"	"Transportr Jwl 1"
"1177"	"Fire Res Jewel 1"
"1178"	"Water Res Jwl 1"
"1179"	"Ice Res Jewel 1"
"1180"	"ThunderRes Jwl 1"
"1181"	"Dragon Res Jwl 1"
"1182"	"Heat Res Jewel 1"
"1183"	"Cold Res Jewel 1"
"1184"	"Wind Res Jewel 1"
"1185"	"Wind Res Jewel 2"
"1186"	"DUMMY 139"
"1187"	"Gathering Jwl 1"
"1188"	"Spree Jewel 1"
"1189"	"Blessing Jewel 1"
"1190"	"Fate Jewel 1"
"1191"	"Fate Jewel 3"
"1192"	"DUMMY 140"
"1193"	"Psychic Jewel 1"
"1194"	"Medicine Jewel 1"
"1195"	"Medicine Jewel 2"
"1196"	"Professor Jwl 1"
"1197"	"Factory Jewel 1"
"1198"	"Evasion Jewel 1"
"1199"	"Evasion Jewel 2"
"1200"	"Potential Jwl 1"
"1201"	"Potential Jwl 2"
"1202"	"Enduring Jewel 1"
"1203"	"Sprinter Jewel 1"
"1204"	"Sprinter Jewel 3"
"1205"	"Capacity Jewel 2"
"1206"	"Capacity Jewel 3"
"1207"	"Sniper Jewel 1"
"1208"	"Gobbler Jewel 1"
"1209"	"Gobbler Jewel 3"
"1210"	"Carver Jewel 1"
"1211"	"Carver Jewel 3"
"1212"	"Footing Jewel 1"
"1213"	"Tectonic Jewel 1"
"1214"	"DUMMY 141"
"1215"	"Jumping Jewel 1"
"1216"	"DUMMY 142"
"1217"	"Draw Jewel 1"
"1218"	"Draw Jewel 2"
"1219"	"Trapmaster Jwl 1"
"1220"	"Physique Jewel 1"
"1221"	"Physique Jewel 2"
"1222"	"Capture Jewel 1"
"1223"	"Capture Jewel 3"
"1224"	"Perception Jwl 1"
"1225"	"Charger Jewel 1"
"1226"	"Charger Jewel 3"
"1227"	"Fresh Air Jwl 1"
"1228"	"Stopflow Jewel 1"
"1229"	"Swimmer Jewel 1"
"1230"	"Diver Jewel 1"
"1231"	"Gambit Jewel 1"
"1232"	"Gambit Jewel 3"
"1233"	"Resistor Jewel 1"
"1234"	"Release Jewel 2"
"1235"	"Catalyst Jewel 3"
"1236"	"Fortitude Jwl 1"
"1237"	"Fortitude Jwl 2"
"1238"	"Salvo Jewel 1"
"1239"	"Salvo Jewel 3"
"1240"	"Dungmaster Jwl 1"
"1241"	"Torchlight Jwl 1"
"1242"	"(No Mask)"
"1243"	"BBQ with Mask"
"1244"	"Sharpen w/ Mask"
"1245"	"Return via Mask"
"1246"	"Slime S"
"1247"	"DUMMY 143"
"1248"	"Flying Wyverns Vol 1"
"1249"	"Flying Wyverns Vol 2"
"1250"	"Flying Wyverns Vol 3"
"1251"	"Bird Wyverns Vol 1"
"1252"	"Bird Wyverns Vol 2"
"1253"	"Brute Wyverns Vol 1"
"1254"	"Brute Wyverns Vol 2"
"1255"	"Brute Wyverns Vol 3"
"1256"	"Leviathans Vol 1"
"1257"	"Leviathans Vol 2"
"1258"	"Leviathans Vol 3"
"1259"	"Fanged Wyverns Vol 1"
"1260"	"Fanged Wyverns Vol 2"
"1261"	"Fanged Beasts"
"1262"	"Invalid Message"
"1263"	"Piscine Wyverns"
"1264"	"Elder Dragons Vol 1"
"1265"	"Elder Dragons Vol 2"
"1266"	"Elder Dragons Vol 3"
"1267"	"Lynians"
"1268"	"Neopteron"
"1269"	"Herbivores Vol 1"
"1270"	"Herbivores Vol 2"
"1271"	"Deviljho"
"1272"	"Brachydios"
"1273"	"Dire Miralis"
"1274"	"Plesioth Vol 1"
"1275"	"Plesioth Vol 2"
"1276"	"Deodorant"
"1277"	"Emperor Hopper"
"1278"	"Elder Dragonbone"
"1279"	"DUMMY 145"
"1280"	"Purecrystal"
"1281"	"Adamant Orb"
"1282"	"Lagiacrus Piel"
"1283"	"DUMMY 146"
"1284"	"Nightmarish Maw"
"1285"	"DUMMY 147"
"1286"	"DUMMY 148"
"1287"	"DUMMY 149"
"1288"	"Slime Coating"
"1289"	"DUMMY 150"
"1290"	"Blossom Cricket"
"1291"	"L. Narg Tailspear"
"1292"	"DUMMY 151"
"1293"	"G. Narg Tailspear"
"1294"	"DUMMY 152"
"1295"	"Agnaktor Cortex"
"1296"	"Revolting Piel"
"1297"	"Cryo Sac"
"1298"	"Flood Sac"
"1299"	"Monster Essence"
"1300"	"DUMMY 153"
"1301"	"Massive Bone"
"1302"	"DUMMY 154"
"1303"	"Prized Pelt"
"1304"	"DUMMY 155"
"1305"	"DUMMY 156"
"1306"	"Speartuna"
"1307"	"Nargacuga Pelt +"
"1308"	"Narga Razor"
"1309"	"VE Ticket"
"1310"	"VE Deluxe Ticket"
"1311"	"VE Bronze Ticket"
"1312"	"VE Silver Ticket"
"1313"	"VE Golden Ticket"
"1314"	"VE Cosmic Ticket"
"1315"	"DUMMY 157"
"1316"	"DUMMY 158"
"1317"	"Maiden Butterfly"
"1318"	"DUMMY 159"
"1319"	"DUMMY 160"
"1320"	"DUMMY 161"
"1321"	"DUMMY 162"
"1322"	"DUMMY 163"
"1323"	"Chum-Chum Ticket"
"1324"	"DUMMY 164"
"1325"	"Lagia Hardhorn"
"1326"	"DUMMY 165"
"1327"	"DUMMY 166"
"1328"	"DUMMY 167"
"1329"	"Heftcorn"
"1330"	"DUMMY 210"
"1331"	"DUMMY 212"
"1332"	"Bullfango Tusk"
"1333"	"DUMMY 168"
"1334"	"DUMMY 169"
"1335"	"DUMMY 170"
"1336"	"Butterfly Beetle"
"1337"	"DUMMY 171"
"1338"	"DUMMY 172"
"1339"	"Diablos Hardtail"
"1340"	"Barroth Lash"
"1341"	"DUMMY 173"
"1342"	"DUMMY 174"
"1343"	"DUMMY 175"
"1344"	"Scalding Pleura"
"1345"	"DUMMY 176"
"1346"	"Crested Crown"
"1347"	"Royal Crest"
"1348"	"Realmless Crown"
"1349"	"Giant Fossil"
"1350"	"DUMMY 177"
"1351"	"R. Ludroth Lash"
"1352"	"Mohran Shard"
"1353"	"Mohran Rockskin"
"1354"	"Mohran Allbrace"
"1355"	"Rathalos Wing"
"1356"	"Plesioth Webbing"
"1357"	"Hrd Ples Webbing"
"1358"	"Fish"
"1359"	"DUMMY 178"
"1360"	"DUMMY 179"
"1361"	"Small Golden Egg"
"1362"	"Bronze Coin"
"1363"	"Silver Coin"
"1364"	"Gold Coin"
"1365"	"Sparkly Fragment"
"1366"	"Plesioth Head"
"1367"	"Uber Plesio Head"
"1368"	"Beast Coin"
"1369"	"Flying Coin"
"1370"	"Piscine Coin"
"1371"	"Brute Coin"
"1372"	"Port Gal (Red)"
"1373"	"Port Gal (Blue)"
"1374"	"Port Gal (Green)"
"1375"	"Port Gal (White)"
"1376"	"Slickaxe"
"1377"	"Mooncatcher Fang"
"1378"	"Glossy Scale"
"1379"	"DUMMY 180"
"1380"	"DUMMY 181"
"1381"	"DUMMY 182"
"1382"	"DUMMY 183"
"1383"	"DUMMY 184"
"1384"	"DUMMY 185"
"1385"	"DUMMY 186"
"1386"	"DUMMY 187"
"1387"	"DUMMY 188"
"1388"	"DUMMY 189"
"1389"	"DUMMY 190"
"1390"	"DUMMY 191"
"1391"	"Thick Skull"
"1392"	"Savory Bear Paw"
"1393"	"Peco Pipes"
"1394"	"Billowy Mane"
"1395"	"Volvidon Tongue"
"1396"	"Quality Mud Pack"
"1397"	"DUMMY 192"
"1398"	"DUMMY 193"
"1399"	"Rathian Loin"
"1400"	"Tender Liver"
"1401"	"P. Rathian Loin"
"1402"	"Supersize Scale"
"1403"	"Rathalos Ribs"
"1404"	"Prime Plesioth"
"1405"	"Diablos Heart"
"1406"	"Bag of Zs"
"1407"	"Large Obsidian"
"1408"	"Duram Truffle"
"1409"	"DUMMY 194"
"1410"	"Zinogre Head"
"1411"	"DUMMY 195"
"1412"	"Nargacuga Eye"
"1413"	"Celestial Scale"
"1414"	"Alabaster Scale"
"1415"	"Worldeater Belly"
"1416"	"DUMMY 196"
"1417"	"DUMMY 197"
"1418"	"DUMMY 198"
"1419"	"DUMMY 199"
"1420"	"DUMMY 200"
"1421"	"DUMMY 201"
"1422"	"DUMMY 202"
"1423"	"DUMMY 203"
"1424"	"DUMMY 204"
"1425"	"DUMMY 205"
"1426"	"Exquisite Meat"
"1427"	"DUMMY"
"1428"	"Top Secret Formula"
"1429"	"Flashbolt Diploma"
"1430"	"DUMMY 207"
"1431"	"DUMMY"
"1432"	"Captain's IOU"
"1433"	"Hades's Skull"
"1434"	"DUMMY"
"1435"	"Crown of Glory"
"1436"	"DUMMY"
"1437"	"DUMMY"
"1438"	"Medal Voucher G"
"1439"	"Far East Sword"
"1440"	"DUMMY"
"1441"	"DUMMY"
"1442"	"Miniature Ticket"
"1443"	"Fierce Soul"
"1444"	"DUMMY 220"
"1445"	"Flying Wyverns Vol 4"
"1446"	"Flying Wyverns Vol 5"
"1447"	"Def Lock Jewel 1"
"1448"	"Sterile Jewel 1"
"1449"	"Aseptic Jewel 1"
"1450"	"Blaze Jewel 1"
"1451"	"Blaze Jewel 2"
"1452"	"Stream Jewel 1"
"1453"	"Stream Jewel 2"
"1454"	"Bolt Jewel 1"
"1455"	"Bolt Jewel 2"
"1456"	"Frost Jewel 1"
"1457"	"Frost Jewel 2"
"1458"	"Dragon Jewel 1"
"1459"	"Dragon Jewel 2"
"1460"	"Tenderizer Jwl 1"
"1461"	"Tenderizer Jwl 3"
"1462"	"Destroyer Jwl 1"
"1463"	"Destroyer Jwl 3"
"1464"	"Throttle Jewel 1"
"1465"	"Throttle Jewel 2"
"1466"	"KO Jewel 1"
"1467"	"Drain Jewel 1"
"1468"	"Drain Jewel 2"
"1469"	"Sonorous Jewel 1"
"1470"	"Artillery Jwl 1"
"1471"	"Resistor Jewel 3"
"1472"	"Nul-Fire Jewel 1"
"1473"	"Nul-Water Jwl 1"
"1474"	"Nul-Thundr Jwl 1"
"1475"	"Nul-Ice Jewel 1"
"1476"	"Nul-Dragon Jwl 1"
"1477"	"Sheath Jewel 1"
"1478"	"Sheath Jewel 2"
"1479"	"Refresh Jewel 1"
"1480"	"Refresh Jewel 2"
"1481"	"Ranger Jewel 1"
"1482"	"SlicePlus jwl 1"
"1483"	"Paracoat Jewel 1"
"1484"	"Paracoat Jewel 2"
"1485"	"Sleepcoat Jwl 1"
"1486"	"Poisoncoat Jwl 1"
"1487"	"Powercoat Jwl 1"
"1488"	"Powercoat Jwl 2"
"1489"	"Rangecoat Jwl 1"
"1490"	"Draincoat Jwl 1"
"1491"	"Stopflow Jewel 2"
"1492"	"Guts Jewel 1"
"1493"	"Guts Jewel 2"
"1494"	"Meateater Jwl 1"
"1495"	"Meatlover Jwl 1"
"1496"	"Slider Jewel 1"
"1497"	"Glider Jewel 1"
"1498"	"Honeybee Jewel 1"
"1499"	"Queenbee Jewel 1"
"1500"	"Biology Jewel 1"
"1501"	"Microbio Jewel 1"
"1502"	"Spirit Jewel 1"
"1503"	"Spirit Jewel 2"
"1504"	"Flawless Jewel 1"
"1505"	"Flawless Jewel 2"
"1506"	"Steady Jewel 1"
"1507"	"Steady Jewel 3"
"1508"	"Fish Jewel 1"
"1509"	"Fish Jewel 2"
"1510"	"Player Jewel 1"
"1511"	"Morale Jewel 1"
"1512"	"Leader Jewel 1"
"1513"	"Leader Jewel 2"
"1514"	"Dust of Life"
"1515"	"KO Jewel 2"
"1516"	"Diablos Hardhorn"
"1517"	"Ghostly Quartz"
"1518"	"Crushing Fang"
"1519"	"Cloudy Moonshard"
"1520"	"Bulky Pelt"
"1521"	"Excellent Fang"
"1522"	"Fish with mask"
"1523"	"Gloamgrass Bud"
"1524"	"Platinum Needle"
"1525"	"Goldmine Fang"
"1526"	"Wyverngold Lode"
"1527"	"Charmer Jewel 1"
"1528"	"Dracophage Bug"
"1529"	"Tamzia Chips"
"1530"	"SlimePlus Jwl 1"
"1531"	"Slimecoat Jwl 1"
"""

NAMES3 = []  # daftar nama MH3U (bawaan NAMES3_DATA; bisa diganti file pengguna)


# ------------------------------------------------------------ MH3U: nama & ikon ---
# Nama item MH3U (ID 0-1531) diambil dari data editor 3usavetools (data/en/items.txt, ID = nomor baris).
# Ikon memakai set MH4U di folder icon/ (kategori + warna), dipilih dengan aturan di bawah.
META3 = {"ic": [], "gr": []}
LEARN3 = {}  # kunci monster -> Counter warna dari item bernama sama dengan MH4U (agar satu monster satu warna)
MON3_ALIAS = {"rath": "rathalos", "narga": "nargacuga", "narha": "nargacuga", "zin": "zinogre",
              "duram": "duramboros", "brach": "brachydios", "agnak": "agnaktor", "urag": "uragaan",
              "uroktor": "uragaan", "plesio": "plesioth", "ples": "plesioth", "lagi": "lagiacrus",
              "bari": "barioth", "diab": "diablos", "peco": "qurupeco", "giggi": "gigginox",
              "nibel": "nibelsnarf", "volvi": "volvidon", "barr": "barroth", "bnaha": "bnahabra",
              "r": "ludroth", "p": "ludroth"}
MON3_COL = {"jaggi": "Blue", "baggi": "Light_Blue", "wroggi": "Purple", "qurupeco": "Red",
            "ludroth": "Light_Blue", "barroth": "Brown", "gobul": "Pink", "rathian": "Green",
            "rathalos": "Red", "gigginox": "White", "lagiacrus": "Blue", "barioth": "Light_Blue",
            "diablos": "Orange", "uragaan": "Yellow", "agnaktor": "Moss", "ceadeus": "Emerald",
            "mohran": "Brown", "deviljho": "Light_Green", "alatreon": "Purple", "arzuros": "Orange",
            "lagombi": "White", "volvidon": "Gray", "nibelsnarf": "Pink", "zinogre": "Blue",
            "nargacuga": "Gray", "duramboros": "Moss", "plesioth": "Light_Blue", "brachydios": "Green",
            "miralis": "Red", "bullfango": "Brown", "slagtoth": "Gray", "bnahabra": "Yellow",
            "altaroth": "Brown", "gargwa": "Brown", "anteka": "Brown", "rhenoplos": "Brown",
            "hydro": "Blue", "spongy": "Blue", "jhen": "Brown", "h": "Brown"}
MON3_DROP = {"fine", "hvy", "hrd", "heavy", "hard", "lrg", "large", "quality", "big", "giant", "great",
             "uncanny", "prized", "plum", "grim", "foul", "deathly", "king's", "imperial"}


def mon3_key(n):
    n = re.sub(r"^[a-z]{1,2}\.\s*", "", n)
    ws = [w for w in re.split(r"[\s]+", n) if w]
    while len(ws) > 1 and ws[0] in MON3_DROP:
        ws.pop(0)
    w = ws[0] if ws else n
    return MON3_ALIAS.get(w, w)


AMMO3_COL = AMMO_COL + [("recov", "Green"), ("dra", "Red"), ("sub", "Gray"), ("ballista", "Gray")]
BAIT3_COL = {145: "Brown", 147: "Yellow", 148: "Green", 149: "Light_Blue", 150: "Pink",
             151: "Red", 153: "Yellow", 154: "Orange"}
SPHERE3_COL = {237: "Brown", 238: "Gray", 239: "Green", 240: "Blue", 241: "Purple", 243: "Red"}
SAC3_COL = [(r"bomb|screamer", "Orange"), (r"poison|toxin", "Purple"), (r"paraly|omniplegia", "Yellow"),
            (r"sleep|coma", "Light_Blue"), (r"flame|inferno|conflagr", "Red"), (r"aqua|torrent|flood", "Blue"),
            (r"thunder|lightning", "Yellow"), (r"frost|freezer|cryo", "Light_Blue")]
GEM3_COL = [("azure", "Blue"), ("deep", "Light_Blue"), ("dark", "Purple"), ("earth", "Brown"),
            ("dire", "Red"), ("pearl", "White")]
BOOK3_KIND = BOOK_KIND + [(r"brute wyvern", "Brown"), (r"leviathan", "Emerald"), (r"deviljho", "Light_Green"),
                          (r"brachydios", "Orange"), (r"miralis", "Red"), (r"plesioth", "Blue")]
PART3_CATS = [(r"webbing", ["Webbing"]), (r"pallium", ["Pallium"]),
              (r"scale|shard|piel\b|pleura|scute|dapples", ["Scale"]),
              (r"hide|pelt|fur\b|skin|mane|plastron|rockskin|rocksin|mossplate|hump|\bcoat\b", ["Hide"]),
              (r"shell|carapace|cortex|scalp|brace|ridge|chine|ebonshell|lobstershell|tailcase|plate\b", ["Shell"]),
              (r"claw|talon|fang|tusk|nail|spike|ripper|razor|needle|antler|spine|spear|quill", ["Claw"]),
              (r"horn|beak|crest|frill|crown", ["Horn"])]
# Aturan tetap per ID (hal yang tidak bisa ditebak dari nama)
SPECIAL3 = {
    31: ("potion", "Medicine", "Light_Blue"), 32: ("potion", "Medicine", "Light_Blue"),
    48: ("food", "Meat", "Light_Blue"), 54: ("food", "Meat", "Pink"), 55: ("food", "Meat", "Orange"),
    59: ("tool", "Knife", "Light_Blue"), 67: ("bomb", "Dung", "Brown"), 68: ("bomb", "Dung", "Brown"),
    71: ("bomb", "Smoke_Bomb", "Purple"), 74: ("tool", "Bottle", "Light_Blue"),
    90: ("tool", "Husk", "White"), 91: ("tool", "Husk", "White"),
    156: ("tool", "Pickaxe", "Brown"), 157: ("tool", "Pickaxe", "Gray"), 158: ("tool", "Pickaxe", "Yellow"),
    159: ("tool", "Bugnet", "Brown"), 160: ("tool", "Bugnet", "White"), 161: ("tool", "Bugnet", "Yellow"),
    162: ("tool", None, None), 163: ("tool", None, None), 164: ("tool", "Spit", "Red"),
    165: ("tool", "Spit", "Orange"), 168: ("tool", None, None),
    89: ("plant", "Seed", "Brown"), 311: ("bone", "Bone", "Blue"), 322: ("part", "Monster_Part", "Red"),
    145: ("tool", "Bait", "Brown"), 147: ("tool", "Bait", "Yellow"), 148: ("tool", "Bait", "Green"),
    149: ("tool", "Bait", "Light_Blue"), 150: ("tool", "Bait", "Pink"), 151: ("tool", "Bait", "Red"),
    153: ("tool", "Bait", "Yellow"), 154: ("tool", "Bait", "Orange"),
    351: ("tool", None, None), 352: ("tool", None, None), 353: ("tool", None, None), 354: ("tool", None, None),
    355: ("tool", None, None), 356: ("tool", None, None), 357: ("tool", None, None), 358: ("tool", None, None),
    1019: ("tool", "Bottle", "Light_Blue"), 1064: ("ticket", "Box", "Brown"),
    1242: ("tool", None, None), 1243: ("tool", None, None), 1244: ("tool", None, None),
    1245: ("tool", None, None), 1358: ("critter", "Fish", "Gray"), 1522: ("critter", "Fish", "Gray"),
}

TREASURE3 = {393, 394, 395, 396, 397, 1099, 1101, 1346, 1347, 1348, 1428, 1435, 1439, 1443}
DECOR3 = r"poogie|plant$|lamp$|fountain$|figure$|^model |guildie|great poogi|port gal|objet$"


def is_dummy3(n):
    return (not n) or bool(re.match(r"^(dummy|dmmy)\b", n)) or n in ("invalid message", "(none)", "--------", "(no mask)", "bbq with mask", "sharpen w/ mask", "return via mask")


def _n3(s):
    return re.sub(r"\s+", " ", re.sub(r"\s+\+", "+", s.strip())).lower()


def classify3_custom(i, n):
    if 92 <= i <= 134:
        return "ammo", ["Ammo"], pick(n, AMMO3_COL, "Gray")
    if 135 <= i <= 143 or "coating" in n:
        return "potion", ["Coating"], "Green" if "slime" in n else pick(n, COAT_COL, "Gray")
    if i in BAIT3_COL:
        return "tool", ["Bait"], BAIT3_COL[i]
    if n.endswith(" bait"):
        return "tool", ["Bait"], pick(n, [("whet", "Light_Blue"), ("shushi|sushi", "Pink"), ("tuna", "Red"),
                                         ("golden", "Yellow")], hc(n))
    if re.search(r"jwl|jewel", n):
        return "jewel", ["Decoration"], hc(re.sub(r"[\d\s]+$", "", n))
    if (1248 <= i <= 1275 and i != 1262) or i in (1445, 1446):
        return "book", ["Book"], pick(n, BOOK3_KIND, hc(n))
    if i in SPHERE3_COL:
        return "sphere", ["Armor_Sphere"], SPHERE3_COL[i]
    if re.search(r"\bsac\b|\bsec\b", n) or n in ("dash extract", "pale extract"):
        return "part", ["Sac"], pick(n, SAC3_COL, hc(n))
    if re.search(r"dragongem|drgnsphire|wyvern gem|pearl|ruby|sapphire", n) and "kelbi" not in n:
        return "ore", ["Decoration"], pick(n, GEM3_COL, hc(n))
    if re.search(r"bone|skull", n):
        return "bone", ["Bone"], hc(n)
    if re.search(r"coin\b", n):
        return "ticket", ["Coin"], hc(n)
    if re.search(r"voucher", n):
        return "ticket", ["Meal_Ticket"], hc(n)
    if re.search(r"ticket|diploma|stamp|commendation|seal\b|iou\b|pass$", n):
        col = pick(n, [("bronze", "Brown"), ("silver", "Gray"), ("gold", "Yellow"), ("cosmic", "Pink"),
                       ("deluxe", "Purple"), (r"^ve ", "Blue")], None) or hc(n)
        return "ticket", ["Ticket"], col
    if i in TREASURE3:
        return "ticket", ["Box"], hc(n)
    if re.search(r"booty|gold needle|wyverngold|fortune fang|pittance fang|platinum needle|goldmine fang", n):
        return "ticket", ["Box"], "Yellow"
    if re.search(DECOR3, n):
        return "decor", [], None
    if re.search(r"fish|tuna|arowana|wanchovy|cutthroat|conch|starfish|goldenfish|silverfish|speartuna|sleepyfish", n) \
            and not re.search(r"bait|scale|fin\b|morsel", n):
        return "critter", ["Fish"], hc(n)
    if re.search(r"beetle|hornfly|hopper|flutterfly|butterfly|rhino|cricket|scarab|bugmaker|bug$|bughopper|yambug|"
                 r"carpenterbug|screamer|husk$", n):
        return "critter", ["Bug"], hc(n)
    if re.search(r"\begg\b", n):
        return "part", ["Egg"], hc(n)
    if re.search(r"mushroom|shroom|toadstool", n):
        return "plant", ["Mushroom"], hc(n)
    if re.search(r"berry|seed|nut\b|pumpkin|acorn|sprout|germ", n):
        return "plant", ["Seed"], hc(n)
    if re.search(r"herb|flower|weed|ivy|felvine|pepper|plant\b|gloamgrass|honey", n):
        return "plant", ["Herb"], hc(n)
    if re.search(r"crystal|lightcrystal|isisium|gracium", n):
        return "ore", ["Chrystal"], hc(n)
    if re.search(r"\bore\b|stone|coal|nugget|fragment|spall|durambolite|meldspar|eltalite|quartz|marcoal|"
                 r"obsidian|moonshard|powderstone", n):
        return "ore", ["Ore"], hc(n)
    if re.search(r"rustshard|ancient shard", n):
        return "ore", ["Rustshard"], hc(n)
    if re.search(r"meat|steak|liver|ration|guts|stomach|tongue|ribs|loin|belly|truffle|bear paw", n):
        return "food", ["Meat"], hc(n)
    if re.search(r"dung|guano|slime$|mud", n):
        return "bomb", ["Dung"], hc(n)
    if re.search(r"broken shell", n):
        return "part", ["Shell"], "Gray"
    return None


def classify3(i, names, by4, n4, byname4, byname3):
    """(group, [kategori ikon], warna) untuk item MH3U dengan ID i."""
    name = names[i] if i < len(names) else ""
    n = _n3(name)
    if i == 0 or is_dummy3(n):
        return "misc", [], None
    if i in SPECIAL3:
        g, c, col = SPECIAL3[i]
        return g, [c] if c else [], col
    if i in (36, 37, 38, 39):
        return "charm", ["Charm"], {36: "Gray", 37: "Emerald", 38: "Brown", 39: "Blue"}[i]
    if n.startswith("ez "):  # versi EZ kembar dengan item aslinya
        j = byname3.get(n[3:])
        if j is not None and j != i:
            return classify3(j, names, by4, n4, byname4, byname3)
    if re.search(r"\bsac\b|\bsec\b", n) or n in ("dash extract", "pale extract"):
        col = {"dash extract": "Yellow", "pale extract": "White"}.get(n) or pick(n, SAC3_COL, hc(n))
        return "part", ["Sac"], col
    k = by4.get(n)  # nama sama dengan item MH4U -> pakai klasifikasi MH4U yang sudah dikurasi
    if k is not None:
        g, c, col = classify(k, n4, byname4)
        if g != "misc":
            if g == "part" and col:
                LEARN3.setdefault(mon3_key(n), collections.Counter())[col] += 1
            return g, c, col
    r = classify3_custom(i, n)
    if r:
        return r
    cats = pick(n, PART3_CATS, ["Monster_Part"])
    mk = mon3_key(n)
    col = LEARN3[mk].most_common(1)[0][0] if mk in LEARN3 and mk in MON3_COL else (MON3_COL.get(mk) or hc(mk))
    return "part", cats, col


def resolve3(cats, color):
    """Ikon MH3U: pakai sprite asli MH3U (warna dibatasi ke yang dipakai game); kategori yang tidak ada di
    sprite MH3U jatuh ke ikon MH4U."""
    for c in cats:
        if AVAIL3.get(c):
            return "MH3U-%s|%s" % (c, norm_color3(c, color))
    return resolve(cats, color)


def build_meta3():
    n4 = list(NAMES)
    by4 = {}
    for j, nm in enumerate(n4):
        by4.setdefault(_n3(nm), j)
    byname4 = {}
    for j, nm in enumerate(n4):
        byname4.setdefault(nm.lower().strip(), j)
    byname3 = {}
    for j, nm in enumerate(NAMES3):
        byname3.setdefault(_n3(nm), j)
    LEARN3.clear()
    for i in range(len(NAMES3)):  # putaran 1: kumpulkan warna per monster dari nama yang sama dengan MH4U
        classify3(i, NAMES3, by4, n4, byname4, byname3)
    ic, gr = [], []
    for i in range(len(NAMES3)):
        g, cats, col = classify3(i, NAMES3, by4, n4, byname4, byname3)
        r = resolve3(cats, col) if cats else ""
        if cats and not r:
            r = resolve3(["Question_Mark"], "Gray")
        ic.append(r)
        gr.append(g)
    bykey = {}
    for j, nm in enumerate(NAMES3):
        bykey.setdefault(mh3u_icons.key(nm), j)
    for nm, (cat, col) in mh3u_icons.load().items():  # ikon asli game (tabel dari wiki: nama -> tipe/warna)
        k = mh3u_icons.key(nm)
        j = bykey.get(mh3u_icons.ALIAS.get(k, k))
        if j is not None and col in AVAIL3.get(cat, ()):
            ic[j] = "MH3U-%s|%s" % (cat, col)
    META3["ic"], META3["gr"] = ic, gr



# ------------------------------------------------------------ Talisman ---
# Talisman ada di box peralatan: blok 16 byte berurutan mulai CH_BASE (riset dari save asli + screenshot game).
#   byte 0 = tipe (06 = talisman) | 1 = jumlah slot (0-3) | 2 = rarity (10 = RARE 10) | 3 = 00
#   byte 4,5 = skill 1 (ID, poin bertanda) | 6,7 = skill 2 (ID, poin bertanda) | 8-15 = 00
# Poin negatif disimpan sebagai 256 - nilai (mis. -2 = FE). Daftar talisman berhenti di blok pertama yang bertipe bukan 06.
CH_BASE = 0x138C
CH_STEP = 16
CH_END = 0x2CEC   # setelah ini ada data lain; area kosong di antara talisman terakhir dan batas ini
EQ_BASE = 0x112C  # awal array box peralatan (senjata, lalu armor, lalu talisman); 38 blok sebelum CH_BASE di save contoh
CH_MAX = (CH_END - EQ_BASE) // CH_STEP  # batas atas teoretis; batas sebenarnya per save: charm_cap()
CH_TYPE = 6

# ID skill (hex) -> nama. Lengkap 0x01-0x7E (126 skill). ID = urutan baris skills.txt (data MH3U Save Editor GUI) + 1; sudah dicocokkan dengan
# tabel FearLess Cheat Engine untuk 60 ID yang sebelumnya diketahui.
SKILLS3 = {
    0x01: "Torso Up", 0x02: "Poison", 0x03: "Paralysis", 0x04: "Sleep",
    0x05: "Stun", 0x06: "Mud/Snow", 0x07: "Antiseptic", 0x08: "Def Lock",
    0x09: "Dungmaster", 0x0A: "Biology", 0x0B: "Attack", 0x0C: "Defense",
    0x0D: "Health", 0x0E: "Rec Speed", 0x0F: "Protection", 0x10: "Sheathing",
    0x11: "FastCharge", 0x12: "Expert", 0x13: "Tenderizer", 0x14: "Destroyer",
    0x15: "KO", 0x16: "Stam Drain", 0x17: "Constitutn", 0x18: "Hearing",
    0x19: "Wind Res", 0x1A: "Tremor Res", 0x1B: "Heat Res", 0x1C: "Cold Res",
    0x1D: "Stamina", 0x1E: "Stam Recov", 0x1F: "Evasion", 0x20: "Evade Dist",
    0x21: "Dive Dist", 0x22: "Sense", 0x23: "Guard", 0x24: "Guard Up",
    0x25: "Auto-Guard", 0x26: "Status", 0x27: "Fire Atk", 0x28: "Water Atk",
    0x29: "ThunderAtk", 0x2A: "Ice Atk", 0x2B: "Dragon Atk", 0x2C: "Elemental",
    0x2D: "Fire Res", 0x2E: "Water Res", 0x2F: "Thunder Res", 0x30: "Ice Res",
    0x31: "Dragon Res", 0x32: "Sharpness", 0x33: "Handicraft", 0x34: "Fencing",
    0x35: "Sharpener", 0x36: "Crit Draw", 0x37: "PunishDraw", 0x38: "Reload Spd",
    0x39: "Loading", 0x3A: "Rapid Fire", 0x3B: "Recoil", 0x3C: "Precision",
    0x3D: "Normal Up", 0x3E: "Pierce Up", 0x3F: "Pellet Up", 0x40: "Normal S +",
    0x41: "Pierce S +", 0x42: "Pellet S +", 0x43: "Crag S +", 0x44: "Clust S +",
    0x45: "Slicing S +", 0x46: "Slime S +", 0x47: "Poison C +", 0x48: "Para C +",
    0x49: "Sleep C +", 0x4A: "Power C +", 0x4B: "C. Range C +", 0x4C: "Exhaust C +",
    0x4D: "Slime C +", 0x4E: "Maestro", 0x4F: "Artillery", 0x50: "Bomb Boost",
    0x51: "Rec Level", 0x52: "Wide-Range", 0x53: "LastingPwr", 0x54: "Hunger",
    0x55: "Gluttony", 0x56: "Eating", 0x57: "Carnivore", 0x58: "Combo Rate",
    0x59: "Combo Plus", 0x5A: "Gathering", 0x5B: "Spd Gather", 0x5C: "Whim",
    0x5D: "Honey", 0x5E: "Charmer", 0x5F: "Fate", 0x60: "Carving",
    0x61: "Tranquilzr", 0x62: "Perception", 0x63: "Psychic", 0x64: "Transportr",
    0x65: "Ranger", 0x66: "Anti-Theft", 0x67: "SpeedSetup", 0x68: "Flame Aura",
    0x69: "Oxygen", 0x6A: "CurrentRes", 0x6B: "Swimming", 0x6C: "Sea Legs",
    0x6D: "Potential", 0x6E: "Survivor", 0x6F: "Gloves Off", 0x70: "Spirit",
    0x71: "Unscathed", 0x72: "FreeElemnt", 0x73: "Blight Res", 0x74: "Status Res",
    0x75: "Unshakable", 0x76: "Guts", 0x77: "Edgemaster", 0x78: "SteadyHand",
    0x79: "Fury", 0x7A: "TeamPlayer", 0x7B: "TeamLeader", 0x7C: "Map",
    0x7D: "Fishing", 0x7E: "BBQ",
}


def _s8(v):
    return v - 256 if v > 127 else v


def _is_charm(plain, o):
    return plain[o] == CH_TYPE and plain[o + 1] <= 3 and 1 <= plain[o + 2] <= 10 and plain[o + 3] == 0


def charm_base(plain):
    """Awal daftar talisman. Box peralatan berurutan: senjata (tipe 07+), armor (tipe 01-05), lalu talisman (tipe 06),
    jadi awalnya bergantung jumlah senjata/armor. Dicari dari awal array (EQ_BASE): blok talisman valid pertama;
    kalau belum ada talisman sama sekali, awalnya = blok kosong pertama setelah senjata/armor."""
    for o in range(EQ_BASE, CH_END, CH_STEP):
        if _is_charm(plain, o):
            return o
        if not any(plain[o:o + CH_STEP]):
            return o
    return CH_END


def charm_cap(plain):
    """Jumlah talisman maksimal yang muat di save ini."""
    return (CH_END - charm_base(plain)) // CH_STEP


def read_charms(plain):
    """Daftar talisman: [slot, rarity, skill1, poin1, skill2, poin2, indeks_asli]. indeks_asli relatif ke awal daftar."""
    out = []
    base = charm_base(plain)
    for i in range((CH_END - base) // CH_STEP):
        o = base + i * CH_STEP
        if plain[o] != CH_TYPE:
            break
        out.append([plain[o + 1], plain[o + 2], plain[o + 4], _s8(plain[o + 5]), plain[o + 6], _s8(plain[o + 7]), i])
    return out


def clean_charms(charms):
    if not isinstance(charms, list) or len(charms) > CH_MAX:
        raise ValueError("Talisman maksimal %d." % CH_MAX)
    res = []
    for n, c in enumerate(charms):
        try:
            sl, ra, s1, p1, s2, p2 = [int(x) for x in c[:6]]
            o = int(c[6]) if len(c) > 6 else -1
        except (TypeError, ValueError):
            raise ValueError("Talisman %d: data tidak valid." % (n + 1))
        if not 0 <= sl <= 3:
            raise ValueError("Talisman %d: slot harus 0-3." % (n + 1))
        if not 1 <= ra <= 10:
            raise ValueError("Talisman %d: rarity harus 1-10." % (n + 1))
        if not (0 <= s1 <= 255 and 0 <= s2 <= 255):
            raise ValueError("Talisman %d: ID skill harus 0-255." % (n + 1))
        if not (-127 <= p1 <= 127 and -127 <= p2 <= 127):
            raise ValueError("Talisman %d: poin skill harus -127 sampai 127." % (n + 1))
        res.append([sl, ra, s1, p1, s2, p2, o])
    return res


def build_charms(plain, charms):
    """Tulis ulang daftar talisman. Talisman lama (indeks_asli >= 0) mempertahankan byte lainnya; yang baru dibuat bersih."""
    charms = clean_charms(charms)
    base = charm_base(plain)
    old = read_charms(plain)
    cap = (CH_END - base) // CH_STEP
    if len(charms) > cap:
        raise ValueError("Talisman maksimal %d pada save ini." % cap)
    for i in range(len(old), len(charms)):  # jangan menimpa data lain tepat setelah daftar talisman
        o = base + i * CH_STEP
        if any(plain[o:o + CH_STEP]):
            raise ValueError("Tidak ada ruang kosong setelah talisman terakhir (data lain menghalangi). Maksimal %d talisman." % len(old))
    blocks = {c[6]: bytes(plain[base + c[6] * CH_STEP: base + (c[6] + 1) * CH_STEP]) for c in old}
    out = bytearray(plain)
    for i in range(max(len(old), len(charms))):  # kosongkan blok yang tidak dipakai lagi
        if i >= len(charms):
            o = base + i * CH_STEP
            out[o:o + CH_STEP] = bytes(CH_STEP)
    for i, (sl, ra, s1, p1, s2, p2, oi) in enumerate(charms):
        blk = bytearray(blocks.get(oi, bytes([CH_TYPE]) + bytes(CH_STEP - 1)))
        blk[0], blk[1], blk[2] = CH_TYPE, sl, ra
        blk[4], blk[5], blk[6], blk[7] = s1, p1 & 255, s2, p2 & 255
        o = base + i * CH_STEP
        out[o:o + CH_STEP] = blk
    return out, charms


# ------------------------------------------------------------ Antarmuka ke server ---
def decode(raw):
    return bytes(raw)


def encode(plain):
    return bytes(plain)


def check(plain):
    if struct.unpack_from("<I", plain, 0)[0] != 0x2C:
        raise ValueError("Header MH3U tidak cocok (harus 2C 00 00 00). Save Wii U belum didukung.")


def read_zenny(plain):
    return struct.unpack_from("<I", plain, ZOFF)[0]


def read_box(plain):
    out = []
    for i in range(SLOTS):
        iid, cnt = struct.unpack_from("<HH", plain, BOX + i * 4)
        if iid == 0 and cnt == 0:
            continue  # MH3U: slot kosong bisa ada di tengah, lewati
        out.append([iid, cnt])
    return out


def build(plain0, slots, zenny=None, charms=None):
    if not isinstance(slots, list) or len(slots) > SLOTS:
        raise ValueError("Data slot tidak valid.")
    plain = bytearray(plain0)
    if zenny is not None:
        zenny = int(zenny)
        if not 0 <= zenny <= ZENNY_MAX:
            raise ValueError("Zenny harus 0-%d." % ZENNY_MAX)
        struct.pack_into("<I", plain, ZOFF, zenny)
    keep_box = [[int(a), int(b)] for a, b in slots] == read_box(plain0)
    for i in range(0 if keep_box else SLOTS):  # box tidak berubah -> biarkan posisi slot asli
        iid, cnt = slots[i] if i < len(slots) else (0, 0)
        iid, cnt = int(iid), int(cnt)
        if i < len(slots) and not (1 <= iid <= MAXID and 1 <= cnt <= 99):
            raise ValueError("Slot %d: ID harus 1-%d, jumlah 1-99." % (i + 1, MAXID))
        struct.pack_into("<HH", plain, BOX + i * 4, iid, cnt)
    cl = None
    if charms is not None:
        plain, cl = build_charms(plain, charms)
    out = encode(plain)
    chk = decode(out)
    if cl is not None and [c[:6] for c in read_charms(chk)] != [c[:6] for c in cl]:
        raise ValueError("Verifikasi talisman gagal, tidak ditulis.")
    if read_box(chk) != [[int(a), int(b)] for a, b in slots]:
        raise ValueError("Verifikasi gagal, tidak ditulis.")
    if zenny is not None and read_zenny(chk) != zenny:
        raise ValueError("Verifikasi zenny gagal, tidak ditulis.")
    return out


def set_names(text):
    NAMES3[:] = parse_names(text)
    build_meta3()


def init(names_file=None):
    NAMES3[:] = parse_names(NAMES3_DATA)
    if names_file:
        NAMES3[:] = parse_names(open(names_file, encoding="utf-8", errors="replace").read())
        print("Nama item MH3U dari file:", len(NAMES3))


def names_ui():
    """Nama menurut ID di file save (indeks UI = ID tersimpan)."""
    return ["--------"] * ID_SHIFT + NAMES3


def meta_ui():
    return {"ic": [""] * ID_SHIFT + META3["ic"], "gr": ["misc"] * ID_SHIFT + META3["gr"]}


try:
    from mh3u_skillinfo import SKILL_INFO3
except ImportError:  # keterangan skill opsional
    SKILL_INFO3 = {}
