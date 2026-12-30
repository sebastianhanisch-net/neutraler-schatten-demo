"""Konstanten: Läufe, Seeds, Gegenproben, Farben und Presets."""

import os

LAEUFE = 100                    # Läufe 1 bis 100: genau die, die in den Zählungen stecken
EICH_SEED = 1000                # Schattenläufe für die Schwellen: Seeds 1000 bis 1099
SCHATTEN_SEED = 2000            # Schatten von Lauf i: 2000 + i - 1
LEER_SEED = 3000                # zweiter Schatten zum Vergleich ganz ohne Auslese: 3000 + i - 1
KERNE = os.cpu_count() or 1

# Name -> (Änderung an der Haupteinstellung, Welten). 8 und 64 Bit und der Zielwechsel betreffen nur das Ziel.
GEGENPROBEN = {
    "100 Lebewesen": ({"n": 100}, ("treppe", "ziel")),
    "400 Lebewesen": ({"n": 400}, ("treppe", "ziel")),
    "Änderungsrate 0,02": ({"u": 0.02}, ("treppe", "ziel")),
    "Änderungsrate 0,5": ({"u": 0.5}, ("treppe", "ziel")),
    "Vorteil 0,05": ({"s": 0.05}, ("treppe", "ziel")),
    "Vorteil 0,3": ({"s": 0.3}, ("treppe", "ziel")),
    "8 Bit": ({"bits": 8}, ("ziel",)),
    "64 Bit": ({"bits": 64}, ("ziel",)),
    "Zielwechsel alle 5": ({"wechsel": 5}, ("ziel",)),
    "Zielwechsel alle 100": ({"wechsel": 100}, ("ziel",)),
}

MASSE = {"jung": "gl6", "lang": "gl3"}
MASS_NAMEN = {"jung": "Jung schon häufig (Gl. 6)", "lang": "Lange überleben (Gl. 3)"}
STUFEN_NAMEN = {"5%": "5 %", "1%": "1 %", "0,1%": "0,1 %"}
WELT_NAMEN = {"treppe": "Endlose Treppe", "ziel": "Wanderndes Ziel"}
DEFAULT_MASS, DEFAULT_STUFE, DEFAULT_LAUF = "jung", "5%", 46

COLOR_TREPPE = "#2F6B65"
COLOR_ZIEL = "#b26a00"
COLOR_SCHATTEN = "rgba(140,140,140,0.9)"
COLOR_UNTER = "rgba(140,140,140,0.65)"
Y_TREPPE, Y_ZIEL = (0, 95), (0, 34)           # feste Achsen der Fortschrittskurven

PRESETS = {
    "Trennt die Welten (Voreinstellung)": {"mass": "jung", "stufe": "5%", "lauf": DEFAULT_LAUF},
    "Meldet beide": {"mass": "jung", "stufe": "1%", "lauf": DEFAULT_LAUF},
    "Zeigt auf die falsche": {"mass": "lang", "stufe": "1%", "lauf": DEFAULT_LAUF},
}
PRESET_HELP = {
    "Trennt die Welten (Voreinstellung)": "Jung schon häufig, Schwelle 5 %: In diesem Lauf liegt nur die Treppe über ihrem Schatten (so in 98 von 100 Läufen).",
    "Meldet beide": "Dasselbe Maß, Schwelle 1 %: beide Welten liegen über ihrem Schatten (so in allen 100 Läufen).",
    "Zeigt auf die falsche": "Lange überleben, Schwelle 1 %: In diesem Lauf liegt das Ziel über seinem Schatten, die Treppe nicht (so in 65 von 100 Läufen).",
}
