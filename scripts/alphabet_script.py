TITLE = "alphabet"
SHOTS = [
    ("s01", "P01", "Every word you are reading right now comes from one small group of traders.", {"traders"}, "push"),
    ("s02", "P02", "Three thousand years ago, writing was a nightmare.", {"nightmare"}, "push_slow"),
    ("s03", "P03", "Hundreds of symbols. Only priests and scribes could learn them.", {"hundreds"}, "pan_right"),
    ("s04", "P04", "But these traders needed something faster. To count goods, and sign deals.", {"faster"}, "push"),
    ("s05", "P05", "So they made a system with just twenty two letters.", {"twenty"}, "push_fast"),
    ("s06", "P06", "One letter, one sound. Anyone could learn it.", {"anyone"}, "pan_left"),
    ("s07", "P07", "They carried it on their ships, across the whole Mediterranean.", {"ships"}, "pan_right"),
    ("s08", "P08", "The Greeks borrowed it. Then the Romans. Then the world.", {"world"}, "push"),
    ("s09", "P09", "Their city traded so much papyrus, the Greeks named their word for book after it.", {"book"}, "tilt_up"),
    ("s10", "P10", "That is where the word Bible comes from.", {"bible"}, "push_slow"),
    ("s11", "P11", "The traders were the Phoenicians. And the city was Byblos.", {"byblos"}, "push_slow"),
    ("s12", "P12", "Byblos is still alive today. In Lebanon.", {"lebanon"}, "pull_slow"),
    ("s13", "P12", "Follow for more stories that end in Lebanon.", {"lebanon"}, "outro"),
]
VOICE, SPEED = "bm_george", 1.05
BOOMS = ["s11", "s12"]
STYLE = ("Dark moody cinematic vector illustration, clean thin white outlines, flat muted colors with soft gradients and fine grain, "
         "deep shadows, warm dramatic light, premium animated documentary style, ancient world. Vertical 9:16. No readable text, no modern letters, no logos.")
PROMPTS = {
    "P01": "Ancient Phoenician merchants in robes and caps at a busy harbor market unloading clay jars and purple cloth from a ship, warm evening light.",
    "P02": "A tired ancient scribe surrounded by towering piles of clay tablets covered in dense tiny cuneiform marks, oil lamp, dark room.",
    "P03": "A huge temple wall covered in hundreds of carved hieroglyph-like symbols, a priest with a torch reading them, tiny figures below.",
    "P04": "A Phoenician merchant counting jars and bags of goods on a dock, scratching tally marks on a wax tablet, ships behind him, hurried mood.",
    "P05": "Close up of a hand carving simple ancient Phoenician-style letter shapes into stone with a chisel, glowing lines, about twenty simple symbols.",
    "P06": "A child and a sailor in ancient clothes learning to write simple symbols in the sand on a beach, smiling, sunset sea behind them.",
    "P07": "A fleet of Phoenician ships with striped sails crossing a wide Mediterranean sea, coastline far away, golden sunlight on the water.",
    "P08": "An ancient Greek scholar in a white toga copying symbols from a Phoenician scroll onto a new scroll, marble columns behind, olive trees.",
    "P09": "An ancient harbor warehouse stacked with rolls of papyrus, Greek buyers bargaining with Phoenician traders, light through wooden beams.",
    "P10": "An old leather-bound book glowing on a wooden stand in a dark stone chapel, candle light, dust floating in the beams.",
    "P11": "The ancient city of Byblos on the Mediterranean coast: stone ruins, a crusader-era castle tower, small harbor with boats, sunset.",
    "P12": "Modern Byblos old harbor at golden hour, small colorful fishing boats, old stone walls, people walking, sea and mountains, peaceful.",
}
LOOK = {
    "P01": dict(light=(1.0, .82, .6), fx=['dust'], close=(.5, .55), z=1.9, ripple=[(0, .75, 1, 1, 3, 1.3)]),
    "P02": dict(light=(1.0, .78, .55), fx=['dust'], close=(.5, .45), z=2.1, ripple=[]),
    "P03": dict(light=(1.0, .8, .55), fx=['dust', 'fog'], close=(.5, .4), z=2.0, ripple=[]),
    "P04": dict(light=(1.0, .85, .65), fx=['dust'], close=(.5, .5), z=2.0, ripple=[]),
    "P05": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .5), z=2.2, ripple=[]),
    "P06": dict(light=(1.0, .82, .6), fx=['sun'], close=(.5, .6), z=2.0, ripple=[(0, .55, 1, .75, 3, 1.2)]),
    "P07": dict(light=(1.0, .88, .7), fx=['clouds', 'sun'], close=(.5, .55), z=1.9, ripple=[(0, .55, 1, 1, 3, 1.3)]),
    "P08": dict(light=(1.0, .88, .72), fx=['dust'], close=(.5, .5), z=2.0, ripple=[]),
    "P09": dict(light=(1.0, .82, .6), fx=['dust'], close=(.5, .5), z=1.9, ripple=[]),
    "P10": dict(light=(1.0, .8, .55), fx=['dust'], close=(.5, .5), z=2.2, ripple=[]),
    "P11": dict(light=(1.0, .8, .6), fx=['sun', 'clouds'], close=(.5, .5), z=1.9, ripple=[(0, .7, 1, 1, 3, 1.2)]),
    "P12": dict(light=(1.0, .85, .65), fx=['sun'], close=(.5, .55), z=2.0, ripple=[(0, .65, 1, 1, 3, 1.2)]),
}
