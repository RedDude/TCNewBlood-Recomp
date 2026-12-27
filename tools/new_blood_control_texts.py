"""New Blood's control instructions, rewritten for the mouse, the keyboard or the controller.

    python tools/new_blood_control_texts.py <New Blood disc>/files > new_blood_control_texts.inc

The same as tools/control_texts.py does for Second Opinion, for New Blood's European disc (RK2P01).
Its operation messages come compressed inside operation/lang/<language>/msg_ope.pak, so the port
rewrites each message in memory when the game opens one of its pages, and the table says where a line
is inside its message instead of inside a file. The disc also has the same messages uncompressed
(operation/lang/<language>/msg_ope/*.bm2), which is what this tool reads.

The table has each line's message, position, length, hash and our new lines; the game's own text is
never copied. A new line may not be longer than the one it replaces and is padded with spaces.

Most lines only name the A Button, and RULES change those words in every line of an operation. The
lines that need more than that are in LINES: (message, line) -> (mouse, mouse and keyboard, mouse and
controller), None keeping the game's line. Lines are counted from 0; messages that share a name (names
are cut at 0x24 bytes) are counted together. The keyboard's keys are the ones the game starts with.

Las instrucciones de New Blood que nombran botones, escritas para el mouse, el teclado o el control.
"""

import re
import struct
import sys
from pathlib import Path

from control_texts import c_string, fnv1a

MESSAGE_ENTRY = 0x40

# language: ([(words, words for the mouse)], [(words, words for the keyboard)]), the first that fit.
RULES = {
    "eng": (
        [(r"press the A Button", "left-click"), (r"the A Button", "left click")],
        [(r"the A Button", "Space")],
    ),
    "fra": (
        [
            (r"appuyez sur le bouton A", "faites un clic gauche"),
            (r"d'appuyer sur le bouton A", "de faire un clic gauche"),
            (r"maintenant enfoncé le bouton A", "maintenant le clic gauche"),
            (r"le bouton A enfoncé", "le clic gauche"),
            (r"le bouton A", "le clic"),
        ],
        [(r"le bouton A", "Espace")],
    ),
    "ger": (
        [
            (r"drücken Sie den A-Knopf", "klicken Sie links"),
            (r"([Hh])alten Sie den A-Knopf gedrückt", r"\1alten Sie die linke Maustaste"),
            (r"Sie dann den A-Knopf gedrückt", "Sie die linke Maustaste"),
            (r"Sie den A-Knopf gedrückt", "Sie die linke Maustaste"),
            (r"Sie den A-Knopf drücken", "Sie links klicken"),
            (r"mit gedrücktem A-Knopf", "mit gehaltenem Klick"),
            (r"mit dem A-Knopf", "mit Linksklick"),
            (r"den A-Knopf", "die Taste"),
        ],
        [
            (r"drücken Sie den A-Knopf", "drücken Sie Leertaste"),
            (r"([Hh])alten Sie den A-Knopf gedrückt", r"\1alten Sie die Leertaste"),
            (r"Sie dann den A-Knopf gedrückt", "Sie die Leertaste"),
            (r"Sie den A-Knopf gedrückt", "Sie die Leertaste"),
            (r"Sie den A-Knopf drücken", "Sie Leertaste drücken"),
            (r"mit gedrücktem A-Knopf", "mit der Leertaste"),
            (r"mit dem A-Knopf", "per Leertaste"),
            (r"den A-Knopf", "die Taste"),
        ],
    ),
    "ita": (
        [
            (r"premi il pulsante A", "fai clic"),
            (r"prema il pulsante A", "faccia clic"),
            (r"di premere il pulsante A", "di fare clic"),
            (r"il pulsante A", "il clic"),
        ],
        [(r"il pulsante A", "Spazio")],
    ),
    "spa": (
        [
            (r"se pulsa el Botón A", "se mantiene el clic"),
            (r"([Mm])antén pulsado el Botón A", r"\1antén el clic izquierdo"),
            (r"pulse el Botón A", "haga clic"),
            (r"pulsa el Botón A", "haz clic"),
            (r"Pulsa el Botón A", "Haz clic"),
            (r"pulsar el Botón A", "hacer clic"),
            (r"el Botón A", "el clic"),
        ],
        [(r"el Botón A", "Espacio")],
    ),
}


# The lines the controller shares with the mouse (its motions are the mouse's too).
def moved(mouse, keys):
    return (mouse, keys, mouse)


# The same line for all three.
def everyone(line):
    return (line, line, line)


# A short name for each message LINES changes.
MESSAGES = {
    "paddles": "MSG_OPE103_START_DEFIBRILLATOR",
    "shock": "MSG_OPE103_OK_PADDLE_PUSH",
    "hands": "MSG_OPE202_START_1HAND",
    "hands again": "MSG_OPE202_CAUTION_2HAND",
    "bone": "MSG_OPE101_OK_BONEPIECE_SCAR_LA",
    "vein": "MSG_OPE404_OK_HUGEHEMATOMA_DRAI",
    "vein again": "MSG_OPE404_MISS_HUGEHEMATOMA_FO",
    "gel": "MSG_OPET01_OK_CLOSE_GEL_1ST",
    "scalpel": "MSG_OPET01_SELECT_SCALPEL",
    "missed": "MSG_OPET01_MISS_OVER_OPEN_ODD",
    "missed again": "MSG_OPET01_MISS_OVER_OPEN_EVEN",
    "bandage": "MSG_OPET01_SELECT_BANDAGES",
    "syringe": "MSG_OPET02_SELECT_SYRINGE",
    "forceps": "MSG_OPET02_SELECT_FORCEPS",
    "tray": "MSG_OPET02_OK_FOREIGN_PULL",
    "drain": "MSG_OPET03_SELECT_DRAIN1",
    "laser": "MSG_OPET03_SELECT_LASER",
    "shadow": "MSG_OPET03_STEP_TUMOR_FINDSHADO",
    "healing touch": "MSG_OPET04_HT_START",
    "healing touch 2": "MSG_OPET04_KEEP_Z",
    "healing touch 3": "MSG_OPET04_CAUTION_Z_RELEASE",
    "episodes": "LABEL01",
}

LINES = {
    "eng": {
        ("paddles", 0): moved("Hold both buttons, push the mouse.", "Now, push forward with the R key."),
        ("shock", 2): ("Hold the right button", "Press Q and Left Shift", "Press LT (L2) and B"),
        ("shock", 3): ("when the indicator", None, None),
        ("hands", 1): ("then click with the left", "then press the", None),
        ("hands", 2): ("mouse button!", "Space bar!", None),
        ("hands again", 1): ("the left button at exactly", "the Space bar at exactly", None),
        ("bone", 2): moved("Use the mouse wheel to turn the", "Press Z or X to turn the"),
        ("vein", 5): moved("Use the mouse wheel for the right", "Press Z or X to find the right"),
        ("vein again", 6): moved("Turn the wheel to line it up.", "Press Z or X to line it up."),
        ("missed", 1): ("guideline and then press", "guideline and then press", None),
        ("missed", 2): ("left click", "Space.", None),
        ("missed again", 1): ("guideline before you press", "guideline before you press", None),
        ("missed again", 2): ("left click", "Space.", None),
        ("bandage", 1): ("sutured area and hold down", "sutured area and hold down", None),
        ("bandage", 2): ("left click", "Space.", None),
        ("bandage", 4): ("end of the sutures and release", "end of the sutures and release", None),
        ("bandage", 5): ("left click", "Space.", None),
        ("forceps", 1): ("shard and hold down", "shard and hold down", None),
        ("forceps", 2): ("the left mouse button.", "the Space bar.", None),
        ("forceps", 3): ("Keep holding the button and pull", "Keep holding Space and pull", None),
        ("tray", 1): ("release the button.", "release Space.", None),
        ("healing touch", 4): ("(right btn)", "(Q key)", "(LT / L2)"),
        ("healing touch 2", 2): ("(hold it)", "(L. Shift)", None),
        ("healing touch 3", 1): ("(Hold the right button)", "(Hold Q and L. Shift)", "(Hold LT and B)"),
        ("episodes", 2): everyone("To change the difficulty, click the"),
        ("episodes", 3): everyone("icon in the upper left"),
        ("episodes", 4): everyone("corner."),
        ("episodes", 5): everyone("To change the number of players, click"),
        ("episodes", 6): everyone("the icon in the upper"),
        ("episodes", 7): everyone("right corner."),
    },
    "fra": {
        ("paddles", 0): moved("Tenez les 2 boutons, poussez", "Poussez vers l'avant avec la"),
        ("paddles", 1): moved("la souris. Les palettes doivent", "touche R. Les palettes doivent"),
        ("shock", 2): ("Gardez le bouton droit", None, None),
        ("shock", 3): ("enfoncé lorsque", "Q et Maj gauche lorsque", "B et LT (L2) lorsque"),
        ("hands", 1): ("superposent, faites un", "superposent, appuyez", None),
        ("hands", 2): ("clic gauche.", "sur Espace.", None),
        ("hands again", 1): ("faire un clic gauche", "appuyer sur Espace", None),
        ("bone", 2): moved("Tournez la molette", "Appuyez sur Z ou X"),
        ("vein", 5): moved("Tournez la molette", "Appuyez sur Z ou X"),
        ("vein again", 7): moved("Tournez la molette", "Appuyez sur Z ou X"),
        ("forceps", 1): ("de verre et maintenez", "de verre et maintenez", None),
        ("forceps", 2): ("le clic gauche.", "Espace.", None),
        ("forceps", 3): ("Maintenez le bouton", "Maintenez Espace", None),
        ("forceps", 4): ("enfoncé et retirez", "enfoncé et retirez", None),
        ("tray", 2): ("relâchez le bouton.", "relâchez Espace.", None),
        ("drain", 6): ("l'hémorragie et gardez", None, None),
        ("drain", 7): ("le clic gauche.", "sur Espace.", None),
        ("shadow", 3): ("jusqu'à l'ombre et faites", None, None),
        ("shadow", 4): ("un clic gauche.", "sur Espace.", None),
        ("healing touch", 4): ("mon index... (bt. droit)", "mon index... (touche Q)",
            "mon index... (LT / L2)"),
        ("healing touch 2", 1): ("autre index! (maintenir)", "autre index! (Maj g.)", None),
        ("healing touch 3", 1): ("(Maintenez enfoncé", None, None),
        ("healing touch 3", 2): ("le bouton droit.)", "Q et Maj gauche.)", "B et LT.)"),
        ("episodes", 2): everyone("Pour changer la difficulté, cliquez sur"),
        ("episodes", 3): everyone("l'icône en haut"),
        ("episodes", 4): everyone("à gauche."),
        ("episodes", 5): everyone("Pour changer le nombre de joueurs, cliquez"),
        ("episodes", 6): everyone("sur l'icône en haut"),
        ("episodes", 7): everyone("à droite."),
    },
    "ger": {
        ("paddles", 1): moved("zu drücken, halten Sie beide", "zu drücken, drücken Sie"),
        ("paddles", 2): moved("Tasten und Maus vorschieben.", "die Taste R."),
        ("shock", 3): ("Halten Sie die rechte", None, None),
        ("shock", 4): ("Taste, wenn die Anzeige", "Q+Shift, wenn die Anzeige", "LT und B, wenn die Anzeige"),
        ("hands", 1): ("einander liegen und klicken Sie", None, None),
        ("hands", 2): ("mit der linken Maustaste!", "die Leertaste!", None),
        ("hands again", 0): ("Konzentration! Sie müssen", "Konzentration! Sie müssen die", None),
        ("hands again", 1): ("genau im richtigen", "Leertaste genau im", None),
        ("hands again", 2): ("Moment links klicken!", "richtigen Moment drücken!", None),
        ("bone", 3): moved("Mausrad drehen, um das", "Z oder X drücken, um das"),
        ("vein", 6): moved("Mausrad drehen, um sie", "Z oder X drücken, um sie"),
        ("vein again", 6): moved("Drehen Sie das Mausrad,", "Drücken Sie Z oder X,"),
        ("forceps", 1): ("Glasscherbe und halten Sie", "Glasscherbe und halten Sie", None),
        ("forceps", 2): ("die linke Maustaste.", "die Leertaste.", None),
        ("forceps", 3): ("Halten Sie die Taste gedrückt", "Halten Sie die Taste gedrückt", None),
        ("tray", 2): ("Sie dann die Taste los.", "Sie dann die Taste los.", None),
        ("healing touch", 4): ("Zeigefinger (rechts)...", "Zeigefinger (Taste Q)...",
            "Zeigefinger (LT/L2)..."),
        ("healing touch 2", 1): ("der anderen Hand (halten)!", "der anderen Hand (Shift)!", None),
        ("healing touch 3", 1): ("entspannen! (Rechte Taste", "entspannen! (Q und Shift",
            "entspannen! (LT und B"),
        ("episodes", 2): everyone("Um die Schwierigkeit einzustellen, klicken"),
        ("episodes", 3): everyone("Sie auf das Feld"),
        ("episodes", 4): everyone("oben links."),
        ("episodes", 5): everyone("Um die Spielerzahl zu ändern, klicken Sie"),
        ("episodes", 6): everyone("auf das Feld"),
        ("episodes", 7): everyone("oben rechts."),
    },
    "ita": {
        ("paddles", 0): moved("Tenga i due tasti e spinga il", "Spinga in avanti con il tasto"),
        ("paddles", 1): moved("mouse: gli elettrodi vanno", "R: gli elettrodi devono essere"),
        ("shock", 2): ("Tenga premuto il tasto", "Prema contemporaneamente", "Prema contemporaneamente"),
        ("shock", 3): ("destro quando l'indicatore", "Q e Maiusc sin. quando l'indicatore",
            "LT e B quando l'indicatore"),
        ("hands", 1): ("faccia clic con il tasto", "prema la barra", None),
        ("hands", 2): ("sinistro.", "spaziatrice.", None),
        ("hands again", 0): ("Si concentri! Deve fare", None, None),
        ("hands again", 1): ("clic esattamente", "Spazio esattamente", None),
        ("hands again", 2): ("al momento giusto!", "al momento giusto!", None),
        ("bone", 2): moved("Usi la rotella per", "Prema Z o X per"),
        ("vein", 5): moved("Usi la rotella per trovare", "Prema Z o X per trovare"),
        ("vein again", 6): moved("Usi la rotella per regolarla!", "Prema Z o X per regolarla!"),
        ("scalpel", 1): ("linea d'incisione e fai", "linea d'incisione e premi", None),
        ("scalpel", 2): ("clic.", "Spazio.", None),
        ("missed", 1): ("della linea di incisione e fai", None, None),
        ("missed", 2): ("clic!", "Spazio!", None),
        ("forceps", 1): ("di vetro e tieni premuto", "di vetro e tieni premuto", None),
        ("forceps", 2): ("il tasto sinistro.", "Spazio.", None),
        ("forceps", 3): ("Tieni premuto il tasto ed", "Tieni premuto Spazio ed", None),
        ("tray", 1): ("e rilascia il tasto.", "e rilascia Spazio.", None),
        ("drain", 6): (None, "ematico e tieni premuto", None),
        ("drain", 7): ("clic.", "Spazio.", None),
        ("laser", 3): (None, "piccolo e tieni premuto", None),
        ("laser", 4): ("clic.", "Spazio.", None),
        ("healing touch", 4): ("(t. destro)", "(tasto Q)", "(LT / L2)"),
        ("healing touch 2", 2): ("(mantieni)", "(Maiusc)", None),
        ("healing touch 3", 1): (
            "(tieni premuto il tasto destro)", "(tieni premuti Q e Maiusc)", "(tieni premuti B e LT)"),
        ("episodes", 3): everyone("fai clic sull'icona"),
        ("episodes", 4): everyone("in alto a sinistra."),
        ("episodes", 6): everyone("fai clic sull'icona"),
        ("episodes", 7): everyone("in alto a destra."),
    },
    "spa": {
        ("paddles", 0): moved("Mantenga ambos botones y empuje.", "Empuje hacia delante con la tecla R."),
        ("shock", 2): (
            "Mantenga pulsado el botón derecho", "Pulse Q y Mayús izq. a la vez",
            "Pulse LT (L2) y B a la vez"),
        ("hands", 0): ("Haga clic izquierdo", "Pulse Espacio", None),
        ("hands again", 1): ("Haga clic izquierdo", "Pulse Espacio", None),
        ("bone", 2): moved("Gire la rueda", "Pulse Z o X"),
        ("vein", 6): moved("Gire la rueda", "Pulse Z o X"),
        ("vein again", 6): moved("Gire un poco la rueda", "Pulse Z o X"),
        ("gel", 3): everyone("de la pantalla. Apunta con el ratón"),
        ("syringe", 10): everyone("Apunta al bote azul con el ratón"),
        ("forceps", 2): ("y mantén el clic izquierdo.", "y mantén pulsado Espacio.", None),
        ("forceps", 3): ("Mantén pulsado el botón", "Mantén pulsado Espacio", None),
        ("tray", 1): ("y suelta el botón.", "y suelta Espacio.", None),
        ("healing touch", 4): ("(Clic der)", "(Tecla Q)", "(LT / L2)"),
        ("healing touch 2", 2): ("(Mantén).", "(Mayús).", None),
        ("healing touch 3", 1): ("(Mantén pulsado el", "(Mantén pulsados", "(Mantén pulsados"),
        ("healing touch 3", 2): ("botón derecho).", "Q y Mayús).", "LT y B)."),
        ("episodes", 2): everyone("Para cambiar el nivel de dificultad, haz"),
        ("episodes", 3): everyone("clic en el icono que aparece en"),
        ("episodes", 4): everyone("la esquina superior izquierda."),
        ("episodes", 5): everyone("Para cambiar el número de jugadores, haz"),
        ("episodes", 6): everyone("clic en el icono que aparece"),
        ("episodes", 7): everyone("en la esquina superior derecha."),
    },
}


def message_lines(message: bytes):
    """(start, text) for each line of a message, both from the message's start.

    A message is its number of pages, where each page starts (from the end of that list) and the
    pages: lines ending in a zero, and commands: 0xFF, a kind and a number of values (two bytes each),
    each value two bytes and four more. A value can look like a letter, so commands are stepped over whole.
    """
    pages = struct.unpack_from(">I", message, 0)[0]
    at = 4 + 4 * pages
    while at < len(message):
        if message[at] == 0xFF:
            at += 5 + 6 * struct.unpack_from(">H", message, at + 3)[0]
            continue
        end = message.find(b"\0", at)
        if end < 0:
            end = len(message)
        if end > at:
            yield at, message[at:end]
        at = end + 1


def messages(data: bytes):
    """(name, bytes) for each message of an MSG2 file."""
    count, table = struct.unpack_from(">II", data, 0x28)
    for index in range(count):
        entry = table + index * MESSAGE_ENTRY
        name = data[entry:entry + 0x24].split(b"\0")[0].decode("ascii", "replace")
        size, offset = struct.unpack_from(">II", data, entry + 0x24)
        yield name, data[offset:offset + size]


def by_rules(line: str, rules: list) -> str | None:
    """The line with the first rule that is in it, or None."""
    for words, new in rules:
        changed, times = re.subn(words, new, line)
        if times:
            return changed[0].upper() + changed[1:] if line[0].isupper() else changed
    return None


def rewrites(files: Path, language: str):
    """(message, start, old bytes, three new lines) for one language."""
    names = {full: short for short, full in MESSAGES.items()}
    left = dict(LINES[language])
    mouse_rules, key_rules = RULES[language]
    paths = [files / f"storyflow/msg/explanation_{language}.bm2"]
    paths += sorted((files / f"operation/lang/{language}/msg_ope").glob("*.bm2"))
    for path in paths:
        counted: dict[str, int] = {}
        for name, message in messages(path.read_bytes()):
            for start, old in message_lines(message):
                line = counted.get(name, 0)
                counted[name] = line + 1
                texts = left.pop((names.get(name), line), None)
                if texts is None:
                    text = old.decode("cp1252", "replace").rstrip()
                    if not text:
                        continue
                    texts = (by_rules(text, mouse_rules), by_rules(text, key_rules), None)
                if any(texts):
                    yield name, start, old, texts
    if left:
        raise SystemExit(f"{language}: no such lines: {sorted(left)}")


def main() -> None:
    show = "--show" in sys.argv
    files = Path([a for a in sys.argv[1:] if a != "--show"][0])
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    seen = set()
    wrong = []
    for language in LINES:
        if not show:
            print(f"    // {language}")
        for name, start, old, texts in rewrites(files, language):
            for text in texts:
                if text is not None and len(text.encode("cp1252")) > len(old):
                    wrong.append(
                        f"{language} {name} at {start}: '{text}' is longer than the {len(old)} it replaces"
                    )
            row = (name, start, len(old), fnv1a(old))
            if row in seen:
                continue
            seen.add(row)
            if show:
                print(language, name, repr(old.decode("cp1252")), "->", texts)
            else:
                quoted = ", ".join("nullptr" if text is None else c_string(text) for text in texts)
                print(f'    {{"{name}", {start}, {len(old)}, 0x{row[3]:08X}u, {{{quoted}}}}},')
    if wrong:
        raise SystemExit("\n".join(wrong))


if __name__ == "__main__":
    main()
