TITLE = "cedars"
SHOTS = [
    ("s01", "P01", "One of the oldest stories ever written is about a forest.", {"forest"}, "push"),
    ("s02", "P02", "A king named Gilgamesh traveled there, to cut its giant trees. A monster guarded it.", {"monster"}, "push_fast"),
    ("s03", "P03", "Egypt's pharaohs wanted that wood too. For their ships, and their coffins.", {"pharaohs"}, "pan_right"),
    ("s04", "P04", "It didn't rot. It smelled sweet. It lasted for centuries.", {"centuries"}, "push_slow"),
    ("s05", "P05", "One Egyptian priest sailed for weeks, just to beg a prince for some logs.", {"beg"}, "pan_left"),
    ("s06", "P06", "King Solomon used it to build his temple in Jerusalem.", {"temple"}, "tilt_up"),
    ("s07", "P07", "Thousands of workers cut it, and floated it down the sea on rafts.", {"rafts"}, "pan_right"),
    ("s08", "P08", "The Romans carved warnings into the rocks. These trees belong to the emperor.", {"emperor"}, "push"),
    ("s09", "P09", "Empire after empire cut them down, until only a few groves were left.", {"few"}, "pull"),
    ("s10", "P10", "Some of the trees still standing are said to be over a thousand years old.", {"thousand"}, "tilt_up"),
    ("s11", "P11", "The tree is the cedar.", {"cedar"}, "push_slow"),
    ("s12", "P12", "And today, it stands in the middle of a flag. The flag of Lebanon.", {"lebanon"}, "pull_slow"),
    ("s13", "P12", "Follow for more stories that end in Lebanon.", {"lebanon"}, "outro"),
]
VOICE, SPEED = "bm_george", 1.05
BOOMS = ["s11", "s12"]
STYLE = ("Dark moody cinematic vector illustration, clean thin white outlines, flat muted colors with soft gradients and fine grain, "
         "deep shadows, dramatic light, premium animated documentary style, ancient world. Vertical 9:16. No text, no letters, no logos.")
PROMPTS = {
    "P01": "A dark ancient forest of colossal cedar trees with wide flat layered branches on a misty mountain, tiny human figure at the bottom, moonlight through the mist.",
    "P02": "An ancient Mesopotamian king with a curled beard and an axe standing at the edge of a giant cedar forest, a huge shadowy monster face with glowing eyes hidden between the trees.",
    "P03": "Ancient Egyptian craftsmen building a large wooden ship and a decorated wooden coffin from cedar planks, Nile palms, torch light.",
    "P04": "A close view of a thick cedar log cut open showing warm reddish grain, fragrant smoke curling from it, sawdust glowing in a beam of light.",
    "P05": "A lone ancient Egyptian priest in white robes on a small ship sailing along a mountainous coast toward a harbor town with cedar-covered mountains behind.",
    "P06": "A grand ancient temple under construction in Jerusalem, workers carrying huge cedar beams, golden evening light, stone walls rising.",
    "P07": "Huge rafts of tied cedar logs floating along a Mediterranean coast, workers with poles standing on them, mountains in the background.",
    "P08": "A Roman soldier chiseling a carved inscription into a rock face at the edge of a cedar forest, a Roman eagle standard behind him, no readable letters.",
    "P09": "A sad landscape of cut cedar stumps covering mountainsides, only a small grove of cedars left on the top, grey sky, falling snow.",
    "P10": "An ancient massive cedar tree with a twisted enormous trunk standing in snow, visitors looking tiny next to it, soft winter light.",
    "P11": "A single majestic cedar tree silhouetted on a mountain ridge at golden sunrise, layered flat branches, clouds below.",
    "P12": "A Lebanese flag waving in the wind on a mountain top: red horizontal stripes top and bottom, white middle band with a green cedar tree in the center, cedar forest and sunset behind. No text.",
}
LOOK = {
    "P01": dict(light=(.55, .75, 1.0), fx=['fog'], close=(.5, .75), z=2.2, ripple=[]),
    "P02": dict(light=(1.0, .75, .55), fx=['fog', 'dust'], close=(.6, .4), z=2.0, ripple=[]),
    "P03": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .55), z=1.9, ripple=[]),
    "P04": dict(light=(1.0, .8, .6), fx=['dust', 'haze'], close=(.5, .5), z=2.2, ripple=[]),
    "P05": dict(light=(1.0, .85, .7), fx=['clouds'], close=(.5, .6), z=2.0, ripple=[(0, .65, 1, 1, 3, 1.3)]),
    "P06": dict(light=(1.0, .82, .6), fx=['dust', 'sun'], close=(.5, .55), z=1.9, ripple=[]),
    "P07": dict(light=(1.0, .85, .7), fx=['clouds'], close=(.5, .6), z=1.9, ripple=[(0, .6, 1, 1, 3, 1.2)]),
    "P08": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .5), z=2.1, ripple=[]),
    "P09": dict(light=(.6, .75, 1.0), fx=['fog'], close=(.5, .35), z=2.0, ripple=[]),
    "P10": dict(light=(.7, .8, 1.0), fx=['fog'], close=(.5, .5), z=1.9, ripple=[]),
    "P11": dict(light=(1.0, .85, .65), fx=['sun', 'clouds'], close=(.5, .45), z=1.9, ripple=[]),
    "P12": dict(light=(1.0, .85, .7), fx=['sun'], close=(.5, .4), z=2.0, ripple=[(0, .1, 1, .7, 5, 1.6)]),
}
