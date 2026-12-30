TITLE = "moussa"
SHOTS = [
    ("s01", "P01", "A poor boy in class was told to draw a bird on a tree.", {"bird"}, "push"),
    ("s02", "P02", "Instead, he drew a castle.", {"castle"}, "push_fast"),
    ("s03", "P03", "His teacher beat him, and ripped the drawing apart.", {"ripped"}, "shake"),
    ("s04", "P04", "The girl he loved had told him: come back when you own a palace.", {"palace"}, "push_slow"),
    ("s05", "P05", "He picked up the pieces, and said: one day, I will show you this for real.", {"real"}, "push"),
    ("s06", "P06", "He had no money. No architect. No machines.", {"money"}, "pan_left"),
    ("s07", "P07", "So he built it himself. Stone by stone, with his own hands.", {"stone"}, "tilt_up"),
    ("s08", "P08", "He carved every stone. No two are the same.", {"every"}, "push"),
    ("s09", "P09", "For decades, his wife and his family built it with him.", {"decades"}, "pan_right"),
    ("s10", "P10", "Years later, he invited the girl to come and see it. She came.", {"came"}, "push_slow"),
    ("s11", "P11", "The boy was Moussa. And his castle still stands today.", {"moussa"}, "tilt_up"),
    ("s12", "P12", "On a hill between Deir el Qamar and Beiteddine. In Lebanon.", {"lebanon"}, "pull_slow"),
    ("s13", "P12", "Follow for more stories that end in Lebanon.", {"lebanon"}, "outro"),
]
VOICE, SPEED = "bm_george", 1.05
BOOMS = ["s11", "s12"]
STYLE = ("Dark moody cinematic vector illustration, clean thin white outlines, flat muted colors with soft gradients and fine grain, "
         "deep shadows, warm dramatic light, premium animated documentary style, Lebanon 1940s. Vertical 9:16. No text, no letters, no logos.")
PROMPTS = {
    "P01": "A 1940s village classroom with wooden desks, a thin poor boy in worn clothes sitting alone with paper and pencil, dusty light through a window, other kids drawing.",
    "P02": "Close up of a child's pencil drawing of a medieval castle with towers and flags on a school paper, the boy's small hands holding the pencil, desk lamp light.",
    "P03": "A strict 1940s schoolteacher in a suit tearing a drawing in half in front of a frightened boy, a wooden cane in his other hand, classmates laughing in the background.",
    "P04": "A teenage girl in a 1940s dress on a village balcony turning away from a shy poor boy standing below holding flowers, stone houses, evening light.",
    "P05": "A boy kneeling on a classroom floor gathering torn pieces of a castle drawing, determined face, a beam of light falling on him.",
    "P06": "A young poor man standing alone on an empty rocky hilltop in the mountains with only a hammer and chisel, sunset, valley below.",
    "P07": "A man lifting and placing heavy carved stones by hand to build a castle wall, scaffolding of wood, Lebanese mountains behind, dust in the air.",
    "P08": "Close up of hands carving intricate patterns into a sandstone block with a chisel, stone chips flying, warm lamp light.",
    "P09": "A family, a woman and children, helping a man build stone castle towers, carrying stones and buckets, mountain village, golden afternoon.",
    "P10": "An elderly woman in a 1980s coat standing in front of a huge stone castle gate looking up in awe, an old man beside her smiling proudly.",
    "P11": "A fairytale stone castle with round towers and battlements on a green hill in the Lebanese Shouf mountains, dramatic clouds, sunbeams.",
    "P12": "Wide aerial view at sunset of a stone castle on a hill between two traditional Lebanese mountain villages with red roofs, valleys and pine trees.",
}
LOOK = {
    "P01": dict(light=(1.0, .85, .7), fx=['dust'], close=(.5, .55), z=2.0, ripple=[]),
    "P02": dict(light=(1.0, .85, .65), fx=['dust'], close=(.5, .45), z=2.2, ripple=[]),
    "P03": dict(light=(1.0, .8, .6), fx=['dust'], close=(.45, .4), z=1.9, ripple=[]),
    "P04": dict(light=(1.0, .75, .6), fx=['dust'], close=(.5, .35), z=2.0, ripple=[]),
    "P05": dict(light=(1.0, .85, .7), fx=['dust'], close=(.5, .6), z=2.1, ripple=[]),
    "P06": dict(light=(1.0, .78, .55), fx=['sun', 'clouds'], close=(.5, .55), z=2.0, ripple=[]),
    "P07": dict(light=(1.0, .82, .6), fx=['dust'], close=(.5, .5), z=1.9, ripple=[]),
    "P08": dict(light=(1.0, .8, .6), fx=['dust'], close=(.5, .5), z=2.2, ripple=[]),
    "P09": dict(light=(1.0, .85, .65), fx=['dust', 'sun'], close=(.5, .55), z=1.9, ripple=[]),
    "P10": dict(light=(1.0, .82, .65), fx=['dust'], close=(.45, .55), z=2.0, ripple=[]),
    "P11": dict(light=(1.0, .88, .7), fx=['clouds', 'sun'], close=(.5, .45), z=1.9, ripple=[]),
    "P12": dict(light=(1.0, .8, .6), fx=['sun', 'fog'], close=(.5, .5), z=2.1, ripple=[]),
}
