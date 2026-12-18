"""The 33 final photos, by inventory number, grouped by chapter (team's choice, 18 Dec 2026).
Gallery order, titles and places live in gallery_selection.json."""
CHAPTERS = {
    "ciel": [92, 88, 93],
    "jour": [146, 148, 31, 149, 150, 41, 157, 158, 170, 67],
    "visages": [165, 122, 153, 155, 154],
    "lampes": [172, 63, 141, 159, 35, 2],
    "bleue": [144, 161, 160, 71, 75, 72, 143, 81, 162],
}
ALL = [n for v in CHAPTERS.values() for n in v]
