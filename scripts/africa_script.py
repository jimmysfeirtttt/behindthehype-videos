TITLE = "africa"
SHOTS = [
    ("s01", "P01", "Two thousand six hundred years ago, a king gave a crew of sailors an impossible order.", {"impossible"}, "push"),
    ("s02", "P02", "Sail south. And don't stop, until you come back home.", {"home"}, "pan_right"),
    ("s03", "P03", "They left from the Red Sea, into an ocean no one had ever mapped.", {"mapped"}, "push_slow"),
    ("s04", "P04", "Every autumn, they pulled their ships onto a strange shore.", {"autumn"}, "tilt_up"),
    ("s05", "P05", "They planted wheat, waited for the harvest, then sailed on.", {"harvest"}, "pan_left"),
    ("s06", "P06", "Storms. Unknown coasts. Nothing but water, for months.", {"storms"}, "shake"),
    ("s07", "P07", "Then something strange happened. The sun moved to the wrong side of the sky.", {"wrong"}, "push"),
    ("s08", "P08", "In the third year, they sailed back home, through the Strait of Gibraltar.", {"third"}, "pan_right"),
    ("s09", "P09", "Nobody believed them. The sun, on the wrong side? Impossible.", {"impossible"}, "pull"),
    ("s10", "P10", "But that one detail is how we know it was true. They had crossed below the equator.", {"true"}, "push_slow"),
    ("s11", "P11", "They may have sailed around Africa two thousand years before Vasco da Gama.", {"africa"}, "pull_slow"),
    ("s12", "P12", "They were Phoenicians, from cities like Tyre and Sidon. Today, those cities are in Lebanon.", {"lebanon"}, "push_slow"),
    ("s13", "P12", "Follow for more stories that end in Lebanon.", {"lebanon"}, "outro"),
]
VOICE, SPEED = "bm_george", 1.05
BOOMS = ["s11", "s12"]
STYLE = ("Dark moody cinematic vector illustration, clean thin white outlines, flat muted colors with soft gradients and fine grain, "
         "deep shadows, dramatic light, premium animated documentary style, ancient world 600 BC. Vertical 9:16. No text, no letters, no logos.")
PROMPTS = {
    "P01": "An ancient Egyptian pharaoh on a throne in a torch-lit hall pointing forward, giving an order to a group of bearded sailors in simple tunics kneeling before him.",
    "P02": "Wooden ancient Phoenician galleys with square sails and rows of oars leaving a harbor at dawn, crowds watching from the docks, sea stretching south.",
    "P03": "A lone ancient galley on a vast dark open ocean at night, enormous waves, tiny ship, stars above, feeling of the unknown.",
    "P04": "Ancient sailors hauling their wooden galley onto a wild unknown beach with strange tropical trees, autumn evening light, footprints in the sand.",
    "P05": "Ancient sailors planting wheat in a small field beside their beached ship, golden wheat growing, simple tents, warm sunset.",
    "P06": "An ancient galley caught in a violent storm at sea, lightning, huge waves crashing over the deck, sailors holding ropes.",
    "P07": "Ancient sailors on deck looking up in confusion at the sun in the sky, a captain pointing at it, long shadows falling the wrong way, open ocean.",
    "P08": "An ancient galley sailing between two huge rocky cliffs at a narrow strait, Mediterranean sea ahead, triumphant morning light.",
    "P09": "Ancient scholars and priests laughing and shaking their heads in a stone hall as a weathered sailor tells his story, scrolls on a table.",
    "P10": "A glowing old map of Africa drawn on papyrus with a dotted route going all the way around the continent, lamp light, compass-like markings.",
    "P11": "A dramatic wide view of a small ancient galley rounding a giant rocky cape at the southern tip of a continent, huge ocean swells, golden light.",
    "P12": "The ancient Phoenician harbor city of Tyre on the Lebanese coast at sunset, stone walls, ships in the harbor, mountains behind, Mediterranean sea.",
}
LOOK = {
    "P01": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .35), z=2.0, ripple=[]),
    "P02": dict(light=(1.0, .85, .7), fx=['clouds'], close=(.5, .5), z=1.9, ripple=[(0, .6, 1, 1, 3, 1.4)]),
    "P03": dict(light=(.55, .7, 1.0), fx=['fog'], close=(.5, .55), z=2.3, ripple=[(0, .5, 1, 1, 4, 1.2)]),
    "P04": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .55), z=1.9, ripple=[(0, .75, 1, 1, 3, 1.4)]),
    "P05": dict(light=(1.0, .8, .55), fx=['dust', 'sun'], close=(.5, .6), z=1.9, ripple=[]),
    "P06": dict(light=(.55, .7, 1.0), fx=['rain', 'shake'], close=(.5, .5), z=1.7, ripple=[(0, .55, 1, 1, 5, 2.2)]),
    "P07": dict(light=(1.0, .9, .7), fx=['sun'], close=(.5, .3), z=2.0, ripple=[(0, .7, 1, 1, 3, 1.2)]),
    "P08": dict(light=(1.0, .85, .7), fx=['clouds'], close=(.5, .6), z=1.9, ripple=[(0, .65, 1, 1, 3, 1.3)]),
    "P09": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .45), z=2.0, ripple=[]),
    "P10": dict(light=(1.0, .8, .55), fx=['dust'], close=(.5, .5), z=2.2, ripple=[]),
    "P11": dict(light=(1.0, .85, .65), fx=['fog', 'sun'], close=(.5, .55), z=2.0, ripple=[(0, .6, 1, 1, 4, 1.3)]),
    "P12": dict(light=(1.0, .8, .6), fx=['sun'], close=(.5, .5), z=2.0, ripple=[(0, .65, 1, 1, 3, 1.2)]),
}
