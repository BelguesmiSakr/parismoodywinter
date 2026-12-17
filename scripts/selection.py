"""The 30 final photos, by inventory number, grouped by chapter (team's choice, 17 Dec 2026).
Gallery order, titles and places live in gallery_selection.json."""
CHAPTERS = {
    "ciel":     [86, 89, 91, 90, 88, 93],
    "rasante":  [41, 4, 40, 55, 157, 149, 150, 152],
    "visages":  [52, 123, 142, 13, 64, 154, 131],
    "lampes":   [35, 60, 63, 172, 160, 70, 72, 143, 1],
}
ALL = [n for v in CHAPTERS.values() for n in v]
