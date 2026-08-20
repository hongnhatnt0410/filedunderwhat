"""A frozen slice of real Etsy data, so the demo runs with no key and no network.

Everything in this file was fetched from api.etsy.com/v3/application on
2026-08-20 and then frozen: the category tree is the real seller taxonomy cut
down to the branches these listings use, and the listings are the real first
100 results for "candle" and for "poster", with their real taxonomy_id and the
title exactly as the seller wrote it.

Two things are deliberately not real:

  * every url is the empty string. The demo must never send anyone to a made-up
    etsy.com address, and a real one would rot the day the listing sells out.
  * one listing keeps its real taxonomy_id (1148) while that category is withheld
    from the frozen tree below. That is the demo's "resolves to nothing" case,
    and it reproduces exactly what 50 of 600 live listings did when resolved
    against the buyer tree instead of the seller tree.

The demo is deterministic: same input, same output, every run, no clock and no
randomness anywhere in this file.
"""

from __future__ import annotations

# The real category that DEMO_TREE deliberately omits. Named here so the tests
# can assert the unresolved branch is actually reachable rather than hoping.
WITHHELD_TAXONOMY_ID = 1148

DEMO_KEYWORDS = ["candle", "poster"]


# The seller taxonomy, cut to the branches the demo listings use: 100 nodes
# under 9 departments, real ids and real names throughout. The live tree has
# 3065 nodes; this is the slice, not a sketch.
DEMO_TREE = [
    {
        "id": 1, "name": "Accessories",
        "children": [
            {
                "id": 40, "name": "Patches & Appliques",
                "children": [],
            },
        ],
    },
    {
        "id": 66, "name": "Art & Collectibles",
        "children": [
            {
                "id": 67, "name": "Collectibles",
                "children": [
                    {
                        "id": 69, "name": "Figurines & Knick Knacks",
                        "children": [],
                    },
                ],
            },
            {
                "id": 75, "name": "Drawing & Illustration",
                "children": [
                    {
                        "id": 77, "name": "Digital",
                        "children": [],
                    },
                ],
            },
            {
                "id": 119, "name": "Prints",
                "children": [
                    {
                        "id": 121, "name": "Giclée",
                        "children": [],
                    },
                    {
                        "id": 2078, "name": "Digital Prints",
                        "children": [],
                    },
                ],
            },
            {
                "id": 128, "name": "Sculpture",
                "children": [
                    {
                        "id": 130, "name": "Figurines",
                        "children": [],
                    },
                ],
            },
        ],
    },
    {
        "id": 199, "name": "Bath & Beauty",
        "children": [
            {
                "id": 216, "name": "Fragrances",
                "children": [],
            },
        ],
    },
    {
        "id": 374, "name": "Clothing",
        "children": [
            {
                "id": 465, "name": "Gender-Neutral Adult Clothing",
                "children": [
                    {
                        "id": 469, "name": "Hoodies & Sweatshirts",
                        "children": [
                            {
                                "id": 2202, "name": "Sweatshirts",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "id": 478, "name": "Tops & Tees",
                        "children": [
                            {
                                "id": 482, "name": "T-shirts",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "id": 562, "name": "Craft Supplies & Tools",
        "children": [
            {
                "id": 6217, "name": "Canvas & Surfaces",
                "children": [
                    {
                        "id": 6598, "name": "Stencils, Templates & Transfers",
                        "children": [
                            {
                                "id": 6844, "name": "Clip Art & Image Files",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 6227, "name": "Molds",
                "children": [],
            },
            {
                "id": 6229, "name": "Patterns & How To",
                "children": [
                    {
                        "id": 6343, "name": "Patterns & Blueprints",
                        "children": [],
                    },
                    {
                        "id": 6346, "name": "Kits",
                        "children": [],
                    },
                    {
                        "id": 12379, "name": "Craft Machine Files",
                        "children": [
                            {
                                "id": 12382, "name": "Embroidery Machine Files",
                                "children": [],
                            },
                            {
                                "id": 12394, "name": "Cutting Machine Files",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 9205, "name": "Beads, Gems & Cabochons",
                "children": [
                    {
                        "id": 6648, "name": "Gemstones",
                        "children": [],
                    },
                ],
            },
        ],
    },
    {
        "id": 891, "name": "Home & Living",
        "children": [
            {
                "id": 1002, "name": "Home Decor",
                "children": [
                    {
                        "id": 1004, "name": "Candles & Home Fragrances",
                        "children": [
                            {
                                "id": 2212, "name": "Candleholders",
                                "children": [
                                    {
                                        "id": 2214, "name": "Candlestick Holders",
                                        "children": [],
                                    },
                                    {
                                        "id": 2789, "name": "Candle Lanterns",
                                        "children": [],
                                    },
                                ],
                            },
                            {
                                "id": 2791, "name": "Candles",
                                "children": [
                                    {
                                        "id": 1005, "name": "Container Candles",
                                        "children": [],
                                    },
                                    {
                                        "id": 1006, "name": "Flameless Candles",
                                        "children": [],
                                    },
                                    {
                                        "id": 1009, "name": "Pillar Candles",
                                        "children": [],
                                    },
                                ],
                            },
                            {
                                "id": 2858, "name": "Home Fragrances",
                                "children": [
                                    {
                                        "id": 1008, "name": "Incense Holders",
                                        "children": [],
                                    },
                                    {
                                        "id": 1014, "name": "Wax Melts",
                                        "children": [],
                                    },
                                    {
                                        "id": 2862, "name": "Sachets",
                                        "children": [],
                                    },
                                ],
                            },
                        ],
                    },
                    {
                        "id": 1023, "name": "Seasonal Decor",
                        "children": [
                            {
                                "id": 1857, "name": "Ornaments",
                                "children": [],
                            },
                            {
                                "id": 6109, "name": "Christmas Trees",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "id": 1027, "name": "Wall Decor",
                        "children": [
                            {
                                "id": 1029, "name": "Wall Hangings",
                                "children": [
                                    {
                                        "id": 2844, "name": "Signs",
                                        "children": [],
                                    },
                                ],
                            },
                        ],
                    },
                    {
                        "id": 12489, "name": "Decorative Storage",
                        "children": [
                            {
                                "id": 1003, "name": "Decorative Bowls",
                                "children": [],
                            },
                            {
                                "id": 1018, "name": "Decorative Trays",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "id": 12490, "name": "Home Accents",
                        "children": [
                            {
                                "id": 1026, "name": "Vases",
                                "children": [],
                            },
                            {
                                "id": 2869, "name": "Statues",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 1031, "name": "Kitchen & Dining",
                "children": [
                    {
                        "id": 1054, "name": "Drink & Barware",
                        "children": [],
                    },
                ],
            },
            {
                "id": 1086, "name": "Lighting",
                "children": [
                    {
                        "id": 1088, "name": "Light Fixtures",
                        "children": [],
                    },
                    {
                        "id": 1089, "name": "Lamps, Shades & Bases",
                        "children": [
                            {
                                "id": 12351, "name": "Lamps",
                                "children": [
                                    {
                                        "id": 2914, "name": "Accent Lamps",
                                        "children": [],
                                    },
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 1096, "name": "Office",
                "children": [
                    {
                        "id": 1102, "name": "Office & School Supplies",
                        "children": [],
                    },
                ],
            },
            {
                "id": 1135, "name": "Spirituality & Religion",
                "children": [
                    {
                        "id": 1136, "name": "Altars, Shrines & Tools",
                        "children": [],
                    },
                    {
                        "id": 1143, "name": "Religious Candles & Incense",
                        "children": [
                            {
                                "id": 1147, "name": "Ritual Candles",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "id": 1250, "name": "Paper & Party Supplies",
        "children": [
            {
                "id": 1251, "name": "Paper",
                "children": [
                    {
                        "id": 1303, "name": "Stationery",
                        "children": [
                            {
                                "id": 1305, "name": "Design & Templates",
                                "children": [
                                    {
                                        "id": 1874, "name": "Templates",
                                        "children": [
                                            {
                                                "id": 12486, "name": "Social Media Templates",
                                                "children": [],
                                            },
                                        ],
                                    },
                                ],
                            },
                        ],
                    },
                    {
                        "id": 1317, "name": "Stickers, Labels & Tags",
                        "children": [
                            {
                                "id": 1326, "name": "Stickers",
                                "children": [],
                            },
                            {
                                "id": 1327, "name": "Tags",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 1330, "name": "Party Supplies",
                "children": [
                    {
                        "id": 1331, "name": "Party Decor",
                        "children": [
                            {
                                "id": 1334, "name": "Banners & Signs",
                                "children": [],
                            },
                            {
                                "id": 1336, "name": "Centerpieces",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "id": 1347, "name": "Party Favors & Games",
                        "children": [
                            {
                                "id": 1349, "name": "Party Favors",
                                "children": [],
                            },
                            {
                                "id": 1350, "name": "Party Games",
                                "children": [],
                            },
                        ],
                    },
                ],
            },
        ],
    },
    {
        "id": 1552, "name": "Toys & Games",
        "children": [
            {
                "id": 1580, "name": "Toys",
                "children": [
                    {
                        "id": 1611, "name": "Learning & School",
                        "children": [],
                    },
                ],
            },
        ],
    },
    {
        "id": 1633, "name": "Weddings",
        "children": [
            {
                "id": 1657, "name": "Decorations",
                "children": [
                    {
                        "id": 1661, "name": "Candles & Holders",
                        "children": [
                            {
                                "id": 6093, "name": "Unity Candles",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "id": 2819, "name": "Serving & Dining",
                        "children": [
                            {
                                "id": 2855, "name": "Table Decor",
                                "children": [
                                    {
                                        "id": 2928, "name": "Table Numbers",
                                        "children": [],
                                    },
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "id": 1664, "name": "Gifts & Mementos",
                "children": [
                    {
                        "id": 1671, "name": "Wedding Favors",
                        "children": [],
                    },
                ],
            },
        ],
    },
]

# (keyword, listing_id, taxonomy_id, title) -- real, in the order Etsy returned
# them on 2026-08-20.
DEMO_LISTINGS = [
    ("candle", 4486873091, 1661, "Vintage epic Partylite 1990s celestial Gardens star and moon bisque fairy lamp"),
    ("candle", 1806483542, 1147, "Road Opener Spell Candle"),
    ("candle", 4446246720, 1148, "Spoil Me Universe Ritual Oil 2oz | Luxury, Endless Abundance, Money Drawing, Sweetening, Divine Favor & Alignment | Sugar Cookie Scent 60mL"),
    ("candle", 4559326041, 2791, "Virgo Candle · Zodiac Affirmation Soy Candle · White Sage & Lavender · Astrology Birthday Gift"),
    ("candle", 4482952476, 1671, "Prénom en cire parfumée pour événements : baptême, anniversaire.."),
    ("candle", 4559325657, 6343, "Cute Halloween Raccoon Witch Amigurumi"),
    ("candle", 4467001777, 1023, "Geschenkidee personalisierbar Kerze Beste Freundin | Windlicht Anhänger Spruch Holz | Weihnachten Ostern Deko Geburtstag Tee | Freundschaft"),
    ("candle", 4559347648, 2862, "Great friends : Hanging lavender sachet with velvet loop ."),
    ("candle", 4377650037, 1005, "Witching Hour | Wood Wick, Soy Candle | Smoky Spice Scent, Crackling Wick, Travel Tin"),
    ("candle", 643098732, 1005, "Fresh Cut Pine | Wood Wick, Soy Candle | Natural Scent, Travel Tin"),
    ("candle", 1753748335, 1005, "12th Year Anniversary Gifts Twelve Year Anniversary Gifts Funny Silk Anniversary Gifts for Husband Wife 12 Years Married 12 Years Silk Gift"),
    ("candle", 999086227, 6346, "Pre-Washed Wool Felt Penny rug Kit - Autumn Beauty - Penny Lane Primitives Candle Mat Kit"),
    ("candle", 4302022347, 1327, "Personalised printed gift tags swing tags for any occasion birthday funeral Eucalyptus wedding baby shower candle gift thank you GLOSS 247"),
    ("candle", 1302157219, 1349, "Handmade Baptism Candle Favors for Guests in bulk, Christening Bulk Favors, 1st Birthday Favors, First Communion Favor, Baby Shower Favors"),
    ("candle", 4550933771, 12394, "Halloween Tealight Holder Laser Cut Bundle, Candle Light Holder Laser Cut File, Gothic Candle Decor, Spooky Wood Lantern, Haunted Sign Laser"),
    ("candle", 4498262725, 1009, "Taufkerze Wal Meer Blau Für Mädchen und Jungen  | Geburtskerze | Taufgeschenk | Patenkerze verschiedene Tiermotive"),
    ("candle", 4304162658, 1009, "Patenkerze passend zur Taufkerze"),
    ("candle", 1401215876, 1349, "Lichthüllen Eukalyptus Kranz| Windlicht personalisiert (ab 2 Stück) zur Taufe, Geburt, Hochzeit und Kommunion"),
    ("candle", 1767518127, 2791, "Hand-Carved Taper Candles – Unique Sculptural Candle Set"),
    ("candle", 4559324641, 2862, "You are Loved : Hanging lavender sachet with velvet loop ."),
    ("candle", 1702018481, 12382, "Du gehst mit - Kreuze - Gotteslobhülle Vollstick"),
    ("candle", 1689626434, 1857, "One Day At A Time Gift Box | Here For You | Candle & Matches | Sympathy Gift for Family Friends | For Her | Thinking of You Gift | Keepsakes"),
    ("candle", 4415985197, 1006, "Personalized Picture LED Tribute Candle,Custom Photo Memorial Candle,Sympathy Candle to Rememberance Loved Ones,Family Bereavement Gifts"),
    ("candle", 1603680912, 2791, "Meditation Candle Gift -  Positive Thinking, Intention Candles, Manifestation Candles, Handmade Prayer Candle with Brass Holder"),
    ("candle", 4514541698, 1009, "Taufkerze Noahs Arche  Für Mädchen und Jungen Taufkerze Floral | Patenkerze | Taufgeschenk | Geschenk zur Taufe"),
    ("candle", 4559341210, 2214, "Vintage Brass Chamberstick Candle Holder, Elongated Finger Loop Handle, Low Profile Mid Century Brass Chamber Stick, Moody Patina"),
    ("candle", 4426222547, 1088, "Big antique French bronze religious church candle holder hanging lamp w floral details, RARE devotional Catholic art for church decor gift"),
    ("candle", 4526203917, 2212, "FOUNDRY – Solid Brass Taper Candle Holder - 1 Piece."),
    ("candle", 4382538033, 1874, "45 Candle Mockup Canva Template Bundle, Amber Candle Jar Mockup, Custom Candle Mockups Template, Amber & Scented Candle Designs"),
    ("candle", 4559346254, 6109, "Vintage Royal Copenhagen Brass Xmas Tree for Candles, Denmark, 4 Pieces, Original Sleeve, Collapses Flat for Storage, 13\" T, 8 1/4\" W"),
    ("candle", 1839883254, 2791, "Druckvorlage Tütenverschluss \"Geburtstag in der Tüte\" PDF Vorlage zum Download und Ausdrucken Selbstausdrucken Geschenkidee Glückwunsch"),
    ("candle", 4533172986, 1326, "Personalised Bridesmaid Wine Lable – Custom Wedding Proposal Gift, Event Merchandise"),
    ("candle", 4559324069, 2791, "Vintage Truck Winter Scene Candle | 9oz Soy Candle"),
    ("candle", 1893979157, 1334, "Blue & Silver 15th Birthday Party Decoration Set"),
    ("candle", 4527418431, 1005, "Nurse Manager Gift Candle, Smells Like World's Best Nurse Manager, Nurse Leader Appreciation Gift, Nurse Manager Recognition Present W214"),
    ("candle", 4535176946, 1005, "Doctor Of Physical Therapy Candle Gift, Smells Like A Badass Physical Therapist, PT Appreciation Gift, DPT Physical Therapy Week Gift W604"),
    ("candle", 916817471, 1336, "Bourbon Stave Center Piece"),
    ("candle", 4559322231, 69, "Ceramic candle holder plate,                 Yankee Candle"),
    ("candle", 4476319039, 2212, "Antique French Decorative Candle Holder"),
    ("candle", 979555626, 2214, "Vintage Teleflora Candle Holder, Flower Planter, Made In Italy, Bowl With Handle"),
    ("candle", 1687668528, 2212, "Lotus Candle Holder"),
    ("candle", 4559323475, 2212, "Fused Art Glass Handkerchief Vase Votive Candle Holder Flowers Red Purple Signed"),
    ("candle", 1763917158, 1009, "Personalisiertes Geschenk zur Taufe, Regenbogen Taufkerze mit Namen, Stumpenkerze für besonderen Anlass, personalisierte Kerze zur Taufe"),
    ("candle", 4507818698, 1018, "Wooden Serving Tray Farmhouse Round Coffee Table Tray Rustic Candle Holder Decor for Kitchen Bathroom"),
    ("candle", 1829495505, 1136, "Candle Scribe: Hand-Forged for Carving Intentions, Incantations, or Bind Runes into a Candle"),
    ("candle", 1351719680, 2914, "Rustic log candle holder, tea light, woodland wedding centerpiece, decor, home , country, christmas decor"),
    ("candle", 4559345402, 2862, "Hanging Lavender Sachet: Natural Sleep Aid, Drawer Freshener in a bird fabric with a velvet loop."),
    ("candle", 1707617774, 216, "Fragrance Oil SAMPLES For Candle Making & Soap Making, Perfumes, Freshies, Wax Melts, Body Butters, Perfume 4ml"),
    ("candle", 4559343534, 2214, "Pair of brass chamberstick candle holders"),
    ("candle", 4322284700, 1005, "7 Year Wedding Anniversary Gift Box Look At Us Zero Homicide Candle Present Marriage Seventh Wedding Couple Milestone Gift V5107"),
    ("candle", 4559323149, 2791, "Pisces Candle · Zodiac Affirmation Soy Candle · Ocean Mist & Lotus · Astrology Birthday Gift"),
    ("candle", 1633040685, 2214, "Vintage A pair of Miniature Mid-Drip Heemskerk Brass Candlesticks"),
    ("candle", 1810495558, 1008, "Moon and Stars Ceramic Incense Holder"),
    ("candle", 1816004934, 6227, "Realistic Date Shape Silicone Mold | 12 Cavity, Soap, Resin & Wax (Not Food Grade)"),
    ("candle", 4395675492, 1026, "Cute Goose Candle Holder, Handmade Goose Cake Topper, Birthday Candle Holder, Ceramic Candle Holder, Unique Mini Ceramic Ornament Gift"),
    ("candle", 1069258769, 6227, "16Pc Mini Marshmallow Silicone Mold- Realistic Marshmallow Mold| Candle| Soap Embeds| | Not Food Grade"),
    ("candle", 4482636604, 1005, "I Survived my Daughter's Wedding Candle, Mother of the Bride Soy Candle, Mother the Bride Gift from Daughter, Wedding Gifts for Parents"),
    ("candle", 4405219513, 1671, "Personalized Wedding Candle Favor, Wedding Gifts,Wedding Gift, Bulk Wedding Gift, Bridal Shower Candle Gift, Wedding Favor, Rustic Favor"),
    ("candle", 1434762314, 2212, "Brass table candleholder , Norwegian candleholder"),
    ("candle", 1807386082, 6227, "Van with Christmas Tree Silicone Mold 6.5 cm, for Epoxy Resin, Polymer Clay, Wax,"),
    ("candle", 1570174205, 2212, "Brass candle holders pair , Golden color candleholders"),
    ("candle", 590937079, 2791, "Acorn beeswax candle Brown ,large beeswax candle. 3 inches tall x 3 Wide"),
    ("candle", 4353041440, 2791, "Menthal Health Gift, Funny Self Care Candle Gift for Her, Positive Affirmation Candle, Scented Soy Candle with Empowering Quote"),
    ("candle", 4349936748, 2791, "Teacher Gift Candle, Funny Teachers Gift Candle, Appreciation Gift for Elementary School Teacher, End of Year Thank You Candle"),
    ("candle", 4353502104, 2791, "Flirty Candle Gift for Girlfriend or Boyfriend, Romantic Valentines Day Present, Anniversary Gift Idea, Cheeky Couples Decor Candle Gift"),
    ("candle", 4348903146, 2791, "Nurse Candle, Nurse Appreciation Week Gift, RN Graduation Gift, Registered Nurse Candle, Health Care Worker Gift, Nursing School Grad Gift"),
    ("candle", 4347805188, 2791, "Elementory Teacher Gift Candle, Funny Teachers Gift Candle, Appreciation Gift for School Teacher, End of Year Thank You Candle"),
    ("candle", 4347476021, 2791, "Nurse Gift, Nurse Graduation Gift Candle, Christian Nurse Scented Candle, Coffee lover Gift, Faith Gift Candle, Aromatherapy Candle Gift"),
    ("candle", 1797804149, 2858, "Non-Toxic Carpet & Fabric Freshener Powder: Pet-Safe Home Deodorizer"),
    ("candle", 1629398737, 1874, "Editable Soap Tag Template, Editable Thank You Boutique Swing Tag, Modern Round Candle Hanging Label Tags, Printable Clothing Tag, MAVI H656"),
    ("candle", 4559211528, 6648, "34\" Natural Smoky Quartz Uncut Chips, Polished Gemstone Nuggets, Loose Smooth Chip, Irregular Shape, Jewelry Making Stone, Reiki Healing"),
    ("candle", 4559344814, 6844, "3D Isometric Autumn Harvest Clipart, Pumpkins, Leaves, Candles (Digital Download)"),
    ("candle", 4519597539, 130, "Handmade Metal Fish Wall Decor, Silver Blue Coastal Fish Sculpture, Nautical Wall Art, Beach House Decor, Ocean Inspired Metal Fish"),
    ("candle", 4491071912, 2869, "Vintage Ornate Pedestal Candle Holders: Red Black Gothic Style Decor"),
    ("candle", 265057748, 2212, "Vintage Lillienthal Candle Holders Blue White Design Ceramic Candle Holders Unique Vintage Retro Design"),
    ("candle", 4559322591, 2214, "Vintage 1988 The Haldon Pair Dove Bird Candle Holders White Blue Ribbon 4\""),
    ("candle", 4491067905, 1054, "Vintage Avon Cape Cod Ruby Red Glass Goblet 1876 Collection | Wine Glass Candle Holder | Colonial Style Pressed Glass"),
    ("candle", 4488610318, 2791, "Mothers Day Candle for Mom, Scented Soy Wax Plaster Pot, Hand Poured Wooden Wick"),
    ("candle", 1058042908, 6227, "2 Styles Fairy Candle Silicone Mold-Butterfly Fairy Candle Mold-Angel Girl Candle Mold-Christmas Candle Decor Mold-Soy Wax Candle Mold"),
    ("candle", 4426941682, 69, "Adorable VINTAGE  WhimsiClay  handmade Santa Cat votive/Tealight and surprise pin"),
    ("candle", 1053816368, 6227, "Venus Torso Silicone Mold: Candle & Soap Making"),
    ("candle", 1658929911, 6227, "Pokemold Cute fox mold set -Resin molds silicone-silicone molds-Keychain Silicone Mold for Resin Casting / Jewelry Making"),
    ("candle", 4559288423, 482, "Breast Cancer Awareness Shirt, Pink October Shirt, breast cancer survivor, pink aesthetic, pink heart, pumpkin shirt, pink coffee"),
    ("candle", 4491064403, 1014, "Velvet Rose And Oud Large Soy Wax Melts | 100% Vegan And Non-Toxic | 4 x 50g"),
    ("candle", 1064121224, 1671, "Personalized Wedding Candle Favors, Rustic Wedding Favors for Guest, Bridal shower favors, Personalized Party Favors, Memorial Candle"),
    ("candle", 4416124727, 1005, "CHAMPAGNERLICHT - 2Stk - Dessertkerze Duftkerze Kerze Geburtstag Hochzeit Weihnachten Geschenk Cupcake Muffin Kaffeebecher Eisbecher Kuchen"),
    ("candle", 1464422560, 1005, "Maid of Honor Proposal Candle: Bestie Gift, Vegan Soy Wax"),
    ("candle", 4458985573, 1003, "Wholesale Bundles - Mini Dough Bowls Stained - Candle Ready"),
    ("candle", 1903862865, 1004, "Abundance Intention Candle – Divine Financial Overflow, Manifestation Gift (9oz)"),
    ("candle", 1889685956, 1004, "Divine Blessings Intention Candle – Spiritual Ritual Gift (9oz)"),
    ("candle", 4491065385, 2858, "Oud Vietnam Ant Rarities High Grade Rare only 250 Grams"),
    ("candle", 1773923301, 6093, "Personalisierte Traukerze mit farbigem Gips-Sockel & floralem Monogramm | Ein elegantes Accessoire für Eure Hochzeit | Hochzeitskerze | H102"),
    ("candle", 1619267478, 216, "BUBBLE CANDLE - Candela di Soia 100 %  disponibile taglia m/s"),
    ("candle", 4394706563, 1611, "Candle Stained Glass Collaborative Poster | Printable Nativity Coloring Mural for Classroom or Homeschool"),
    ("candle", 4353558537, 2214, "Pair of Vintage Pewter Candlestick Holders | Mid-Century Baluster Form"),
    ("candle", 1683720539, 1349, "Personalized Ribbon Bows: Baptism Favors, Wedding Decor"),
    ("candle", 4559322377, 2862, "Hanging Lavender Sachet: Natural Sleep Aid, Drawer Freshener in a bird fabric with a velvet loop."),
    ("candle", 1442228098, 1005, "Candles - designs, colours, shapes, sizes  personalised and gift box sets available. All products used 100% Natural and Pure"),
    ("candle", 4404038149, 2789, "Wikinger Deko, Windlicht Hati & Sköll, hochwertiges Kristallglas, Yggdrasil,  Vikings, Valhalla, Kerzenhalter, Odin, Hati Skalli Wölfe"),
    ("candle", 1619271114, 1005, "Handmade Premium Ceramic Candles Inspired by Antiquity& Nature"),
    ("poster", 1104690268, 1027, "Bob Marley Poster Music Canvas Poster Wall Art Decor Home Decor Frameless"),
    ("poster", 1063026228, 1027, "Gustav Klimt Canvas, Water Snakes 1907 Print Reproduction"),
    ("poster", 964633819, 1027, "The Garden of Earthly Delights Reproduction Print, Bosch Garden Canvas 3 PANEL"),
    ("poster", 4559346994, 1027, "Burgundy Floral Wall Art | Moody Autumn Botanical Print | Dark Floral Poster"),
    ("poster", 4412629612, 1027, "Shanty Creek Michigan Travel Poster Painting Golf Course Landscape Wall Art"),
    ("poster", 4425668568, 1027, "Shanty Creek Resort Poster, Shanty Creek Travel Print, Shanty Creek Wall Art, Shanty Creek Ski Resort, Shanty Creek Resort Michigan Artwork"),
    ("poster", 4306589269, 2078, "Lobster Wall Art, Coastal Kitchen Decor, Red Lobster Printable, Nautical Beach House Art, Blue Stripe Sea Life Poster, Digital Download"),
    ("poster", 4559347008, 1027, "Set Of 3 Posters | Maldon Watercolour Art | Neutral Essex Coast"),
    ("poster", 4536915859, 40, "Olympic National Park Travel Poster Style Iron-On Patch, Washington Nature Souvenir Badge, Hiking Camping Adventure Patch"),
    ("poster", 4559346988, 121, "Vintage Mediterranean Wall Art, Italian Coastal Print, European Travel Poster, Rustic Gallery Wall Decor"),
    ("poster", 4538979760, 1027, "Houston Poster USA Travel Print Vintage Wall Art Home Decor Gift"),
    ("poster", 4559345674, 1027, "Funny Bathroom Quote Poster, Flush Again Print, Blue Toilet Humour Wall Art"),
    ("poster", 4556948155, 121, "Folk Floral Wall Art, Colorful Birds Garden, Cream Cottage Living Room Vertical Canvas Print"),
    ("poster", 1879646465, 1102, "Cutesy Amazing Work Coming Soon Posters, Bright Colorful Bulletin Board Display, Student Work Classroom Posters, Composition Book Theme"),
    ("poster", 4559232963, 1029, "Personalised Star Map, Funfair Night Sky Print, First Date Anniversary Gift"),
    ("poster", 4559346746, 1027, "Green Fish Watercolor Print, Fish Nursery Wall Art, Baby Boy Room Decor, Ocean Animal Poster, Fishing Nursery Art, Kids Wall Decor"),
    ("poster", 4501683296, 1027, "Balinese Cat Print, Vintage Striped Cat Decor, Watercolor Pet Wall Art Siamese, Animal Cottagecore Poster (unframed)"),
    ("poster", 4495447246, 1334, "Funeral Welcome Sign Collage, Memorial Photo Board Photo Collage, Celebration of Life Poster, Editable Canva Template, Memory Decor"),
    ("poster", 4559291041, 121, "Cowboy Cat Poster, Western Funny Vintage, Folk Art Illustration, Rustic Wall Art"),
    ("poster", 1659226945, 2844, "Personalised 30th Anniversary Gift, Printed Metal Poster, 30th Wedding Gift, Awesome Together"),
    ("poster", 732711760, 121, "Thyroid Gland Print Anatomy Poster Rainbow Wall Art Watercolor Structure of Human Thyroid Endocrine System Medical Endocrinology Decor A216"),
    ("poster", 4559280620, 121, "Botanical Bouquet Poster, Vintage Floral Wall Art, Mid-Century Modern Flower Print"),
    ("poster", 4559262327, 121, "Frog Lily Pad Poster, Vintage Linocut Nature Pond Wall Art, Japanese Woodcut Botanical Print"),
    ("poster", 4559317248, 121, "Bird Heart Poster, Anatomical Wildflowers Wall Art, Surreal Vintage Botanical Collage"),
    ("poster", 4559263067, 121, "Rearing Horse Poster, Cowboy Ufo Western Surreal Pop Art, Vintage Rodeo Wall Art"),
    ("poster", 4559304860, 121, "Whale Collage Poster, Ocean Swimming Whales, Vintage Folk Art Wall Art, Coastal Textile Style"),
    ("poster", 4559260159, 121, "Dog Nose Poster, Two Dogs Close Portrait, Vintage Botanical Animal Art Print"),
    ("poster", 4559295943, 121, "Cottagecore Tiger Poster, Animal Wall Art, Whimsical Botanical Print, Sage Green Nursery Decor"),
    ("poster", 4559280109, 121, "Samurai Frog Poster, Japanese Animal Art Print, Ukiyo-E Folk Art Calligraphy, Vintage Illustration"),
    ("poster", 4559291713, 121, "Puffer Fish Poster, Japanese Vintage Ocean Life, Mid-Century Folk Art Wall Art"),
    ("poster", 4559287325, 121, "Layered Landscape Poster, Bonsai Tree Fox Mountain, Abstract Nature Japanese Collage Art Print"),
    ("poster", 1520663015, 1611, "Counting Anchor Chart | Kindergarten"),
    ("poster", 4559346636, 482, "Unisex Kansas is a band EST. 1974 - Vintage Grapich Merch"),
    ("poster", 4378018327, 2078, "Cheetah Poster for Girls Room, Pink Safari Nursery Wall Art, Printable Kids Room Decor"),
    ("poster", 4366118476, 2078, "Y2K Good Vibes Poster: Retro 90s Teen Room Decor (Digital Download)"),
    ("poster", 4486892048, 2202, "Bruce Springsteen Land of Hope Dreams Tour T-Shirt, Comfort Colors Garment-Dyed Tee"),
    ("poster", 4329798999, 2078, "ENTIRE SHOP SALE, 35,000 Mega Bundle, Printable Wall Art, Gallery Wall Set, Bundle Wall Art, Trendy Maximalist Posters, Digital Download"),
    ("poster", 1281285620, 2078, "Custom Quote | Modern Font | Phrase or Song Lyrics, Special Gift, Present | Birthday Gift | Anniversary | Wedding Song | Favourite Saying"),
    ("poster", 1788901740, 2078, "Affirmation Poster in German, German Therapy Office Decor, Calming Corner Print, Daily Affirmations, Mental Health, Digital Download"),
    ("poster", 4488341807, 77, "Cool Kids Club Poster, Colorful Kids Retro Print, Playroom Wall Art (Digital Download)"),
    ("poster", 4559324609, 1027, "New Orleans Poster USA Travel Print Wall Art Home Decor Gift"),
    ("poster", 4353545666, 2078, "Paros Greece Travel Poster: Coastal Wall Art Print (Digital Download)"),
    ("poster", 4559324495, 2078, "Trippy Abstract Optical Illusion Print"),
    ("poster", 4559346430, 1027, "Dog in Ghost Costume with Pumpkin Canvas Print – Halloween Art"),
    ("poster", 4549220111, 2078, "Praise God From Whom All Blessings Flow PRINTABLE, Blue Vintage Floral Christian Decor, Doxology Wall Art, *DIGITAL DOWNLOAD*, Faith Poster"),
    ("poster", 4559346370, 1027, "Seattle Poster USA Travel Print Wall Art Home Decor Gift"),
    ("poster", 4559323621, 1027, "Nice Bum Funny Pink Poster, Retro Bathroom Wall Art, Cheeky Humour Print Gift"),
    ("poster", 4558990923, 1027, "Pink Peony Wall Art Set, Pastel Floral Bow Prints, Personalized Initial Poster, Dorm Room Decor, Back to School Digital Download"),
    ("poster", 4559324067, 1027, "Wildflower Meadow Print | Botanical Wall Art | Neutral Floral Decor"),
    ("poster", 4449714436, 1334, "Waiting to Exhale Pajama Party Welcome Sign, Girls Night Printable Poster, Editable Canva Template, DIY Text, Instant Download"),
    ("poster", 4371969388, 2078, "SEPTEMBER, signed poster 18X24\""),
    ("poster", 4559346056, 1027, "Octopus Cooking Print | Quirky Kitchen Wall Art | Watercolor Animal Illustration"),
    ("poster", 4502425197, 1027, "Cherry Blossom Wall Art | Botanical Oil Painting Print | Pink Floral Poster"),
    ("poster", 1859568889, 2078, "PSYCH Window (poster / print)"),
    ("poster", 4353545128, 2078, "Beaver Spirit Animal Print: Rustic Woodland Wall Art (Digital Download)"),
    ("poster", 4559346226, 2078, "JANUARY 14TH Birthday Poster | Fun Music Trivia From This Day | Gift For Music Lovers | Printable | Frameable"),
    ("poster", 4390635315, 1874, "Editable Couple Green Matchbook Poster Template | Custom Romantic Collage Canva Template | Personalized Couple Gift | Printable Love Art"),
    ("poster", 4559346192, 2078, "Japanese Train Station Travel Poster, Japan Railway Wall Art, Art Deco Travel Print, Railway Station Decor"),
    ("poster", 4559346164, 1029, "Vintage Halloween Framed LED Wall Art Set of 2, Ghost Pumpkin Black Cat Posters, Fall Decor Night Light, Personalized Gift"),
    ("poster", 1304360471, 2078, "Color and Shape Classroom Posters, Modern Calm Decor (Digital Download)"),
    ("poster", 4549684784, 2078, "Dark Academia Horizontal Wall Art Gothic Grim Reaper and Red Haired Woman Poster Extra Large Oversized Moody Print Above Bed or Sofa"),
    ("poster", 4466682378, 1027, "Silly Goose Print - Why so serious goose - Quirky Animal Wall Art"),
    ("poster", 1563409441, 2078, "Instant Download Nice France Map Print Nice Map Poster Digital Map Nice Printable Map Black And White Home Print Map Wall Art Nice Poster"),
    ("poster", 4559323997, 2078, "Custom Photo Mat Wall Art: Neutral Striped Fabric Passepartout Poster, Custom Gift Personalized Photo Print (Digital Download) #C52"),
    ("poster", 4558689991, 2078, "Good Food Good Mood Kitchen Poster, Pink Heart Wall Art, Fun Dining Room Print"),
    ("poster", 4559345970, 1027, "Boston Poster USA Travel Print Wall Art Home Decor Gift"),
    ("poster", 4506998208, 1027, "The Northman Movie Poster Print, Epic Historical Film Wall Art Decor"),
    ("poster", 4378543180, 1027, "Frankenstein Bathroom Print - Funny Horror Bathroom, Gothic Home, Vintage Monster, Halloween Humor"),
    ("poster", 4559323645, 1027, "Wildflower Meadow Print | Botanical Wall Art | Rustic Nature Poster"),
    ("poster", 4559323647, 1027, "Moonlit Water Staircase Print | Botanical Garden Wall Art | Night Nature Poster"),
    ("poster", 4304444579, 2078, "100 Vintage Gallery Wall Art Prints, Antique Oil Painting, Botanical Sketch (Digital Download)"),
    ("poster", 1649438897, 2078, "Family Tree Template 7 Generation, Family Tree Chart, 24x36\" Poster, Family Reunion, Pedigree Chart, Genealogy Chart, Fillable PDF"),
    ("poster", 4534072021, 1027, "The Wolf of Wall Street 2013 Poster, Movie Art Print, Newspaper Style, Cinema Decor"),
    ("poster", 1738227511, 1027, "Chicago House Music Poster: Melodic Techno Wall Art"),
    ("poster", 4539546238, 2078, "Donald Casino Cash Table | Black and White Print | Luxury Wall Art | Money Photography Poster | Office Decor | Modern Artwork"),
    ("poster", 4542259477, 1350, "Fidget Trading Mat Bundle, Poster Game Printable | Viral Sensory Toy for Kids with Autism | Party Game | PDF"),
    ("poster", 1321854342, 2078, "Art The Lotus Warframe Poster, Canvas Poster, Poster Print, Canvas Art Poster Wall Art Picture Print Modern Family bedroom Decor Posters"),
    ("poster", 4559323763, 1027, "Nashville Poster USA Travel Print Wall Art Home Decor Gift"),
    ("poster", 4558689849, 2078, "Ciao Star Poster, Yellow Blue Striped Italian Wall Art, Playful Kitchen Print"),
    ("poster", 4559323713, 1027, "Lake Como, Italian Travel Poster, Digital Download"),
    ("poster", 4559322491, 1027, "Gift for Someone with Chronic Illness, Chronic Pain Gift, Invisible Illness Gift, Spoonie Gift, You're Doing Better Than You Think Print PDF"),
    ("poster", 1250505995, 2928, "Retro 70s Flower Table Number and Seating Chart Bundle (Instant Download) R2"),
    ("poster", 4559345678, 2078, "Capri Italy Wall Art, Mediterranean Boat Print, Amalfi Coast Travel Poster, Luxury Coastal Decor, Italian Print, Old Money Aesthetic Art"),
    ("poster", 4500736845, 2078, "Burgundy and Pink Wall Art, Dusty Rose Girls Room Print Set of 11, Hand Drawn Cute Bugs Bees, Positive Affirmations, Flowers, Strawberries,"),
    ("poster", 4328700197, 2078, "Set of 12 Vintage National Parks Art Print, National Parks Poster, National Park Painting, National Parks Landscape Art, Mountain Landscape"),
    ("poster", 4491067991, 2078, "Old Garden Seed Print: Retro Kitchen Poster, Farmhouse Decor"),
    ("poster", 4559345394, 1027, "Autumn Leaves Print | Watercolor Oak Foliage and Acorns Wall Art"),
    ("poster", 1881830909, 2078, "U.S. Armed Forces Posters, Military Wall Art, Army, Navy, Space, Air Force, Coast Guard, National Guard Poster Bundle, Patriot Gift Set"),
    ("poster", 4559345398, 1027, "Garden Staircase Watercolor Print | Botanical Night Path Wall Art | Midnight Garden Landscape"),
    ("poster", 4559323353, 1027, "Autumn Meadow Wildflower Print | Rustic Botanical Wall Art | Fall Floral Poster"),
    ("poster", 1763915056, 1027, "Lotus Flower Art, Modern Canvas Art, Luxury Art Decor, Abstract Poster Art, Golden Flower Art, Gold Art Decor,  Framed Canvas Art,"),
    ("poster", 4559345554, 1027, "Austin Poster USA Travel Print Wall Art Home Decor Gift"),
    ("poster", 4558689761, 2078, "Colourful Breakfast Food Pattern Kitchen Poster, Watercolour Painterly Wall Art Print"),
    ("poster", 877073407, 1027, "Custom Night Sky Print | Personalised Constellation Star Map Wall Art Poster | Framed Anniversary Gift"),
    ("poster", 4387111728, 2078, "Reiki Principles Printable Reiki Symbols Printable Just for Today Reiki Spiritual Healing Poster Reiki Master Gift Instant Download PDF"),
    ("poster", 1753487000, 2078, "Limoncello Spritz Cocktail Print •  Cocktail Poster •  Bar Cart Wall Art Print •  Trendy Kitchen Print  • Cocktail Bar Cart Print"),
    ("poster", 4559323445, 12486, "Homecoming flyer template editable, Canva homecoming poster, school dance flyer, modern party flyer, instant download, printable"),
    ("poster", 1104417843, 121, "Chakra Meditation Art Print | Healing Affirmations Wall Decor"),
    ("poster", 4387515785, 2078, "Diamonds And Drinks Print Trendy Feminine Wall Art Prints Neutral Bar Cart Poster Oil Paintings Kitchen Decor Vintage Retro Printable #A001"),
    ("poster", 4551251842, 1334, "Custom Cheer Banner, Personalized Cheerleader Poster, Senior Night Banner, Team Photo Display, Cheerleading Decor"),
]


def listings(keyword):
    """The demo's answer to a search. Shaped exactly like /listings/active."""
    out = []
    for kw, listing_id, taxonomy_id, title in DEMO_LISTINGS:
        if kw != keyword:
            continue
        out.append({
            "listing_id": listing_id,
            "title": title,
            "taxonomy_id": taxonomy_id,
            # Deliberately empty. See the module docstring.
            "url": "",
        })
    return out


def count(keyword):
    """What Etsy reported as the total number of matches, on 2026-08-20."""
    return DEMO_TOTALS.get(keyword)


# The "count" field from the live search response on 2026-08-20 -- how many
# active listings Etsy said matched the word in total, of which the demo holds
# the first 100.
DEMO_TOTALS = {"candle": 1557088, "poster": 5479756}
