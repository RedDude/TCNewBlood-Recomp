# Trauma Center: New Blood – native PC port / port nativo para PC

[English](#english) · [Español](#español)

| | |
|---|---|
| ![The title screen / La pantalla de título](docs/images/game-title.jpg) | ![An operation / Una operación](docs/images/game-operation.jpg) |
| ![The briefing before an operation / La junta antes de una operación](docs/images/game-story.jpg) | ![Choosing the surgeon / Eligiendo al cirujano](docs/images/game-surgeon.jpg) |

---

## English

A native PC port of *Trauma Center: New Blood* (Wii) by static recompilation: the game's PowerPC
code is translated to C++ and compiled for your computer, with no emulator, on top of
[WiiCompiled](https://github.com/patchzyy/wiicompiled)'s runtime. It grew out of the
[*Trauma Center: Second Opinion* port](https://github.com/RodoLy/TraumaCenterSORecomp).

> **Early test build.** New Blood starts, reaches the title screen and goes into its story and
> operations on Windows. Not every operation has been played through, so expect rough edges; reports
> with the newest log are welcome. There is no release to download yet (see [How to play](#how-to-play)).

**This repository contains no game data.** You need your own disc: the European (and Australian)
*Trauma Center: New Blood*, ID `RK2P01`, with the game in English, French, German, Spanish and
Italian. The USA disc of New Blood is not supported. The package builds the game on your computer
from your disc.

### What it has

- **Native**: the game runs as a Windows program, with its own `TraumaCenterNB.exe`.
- **Play with the mouse**: the mouse is the Wii Remote's pointer. Mouse only, mouse and keys, or
  mouse and a controller.
- **Two players**: the mouse and keyboard are the first player's; the second joins with a game
  controller.
- **A real Wii Remote** works too, paired from the launcher.
- **16:9**, as the game draws it on a widescreen TV.
- **Control texts that match your controls**: the game's instructions speak of the mouse, the
  keyboard or the controller instead of the Wii Remote.
- **Quick start** (F10 > Mods): go straight to any operation, choosing the save file, difficulty,
  surgeon and number of players.
- **Second Opinion's operations in co-op** (being tested): with its disc in the launcher too,
  a button on the episode screen shows them. See [the details](docs/SECOND_OPINION_IN_NEW_BLOOD.md#english).
- **Comfort options**, all off at first: skip the start-up screens and the opening movie, offer to
  skip the story the first time too, skip text, hold the click to read on, or go on by itself when
  the voice ends.
- **A launcher** to choose the disc, prepare the game and change its options, controls and mods.

### Controls

- **Point**: move the mouse.
- **Menus and dialogue**: left click.
- **Pick a tool**: click it in the ring at the bottom left (or keys 1 to 8 in *Mouse + keys*).
- **Use the tool**: left click, or hold it and drag. In *Mouse + keys*, Space does the same.
- **Healing Touch**: hold the right click and draw.
- **Pause**: the mouse's back side button, or P.

What the Wii does by moving the controllers:

| On the Wii | Mouse only | Mouse and keys |
|---|---|---|
| Defibrillator: place the paddles | Hold both buttons and move the mouse forward | R |
| Defibrillator: the shock | Hold the right click | Left Shift and Q together |
| Turn bone fragments and screws | Hold the left click on the piece and turn the wheel | Hold Space on the piece and hold Z or X |
| Pull out plugs | Hold the left click on the plug, then the right click too, and move the mouse back | Hold Space on the plug and press F |

Keys and controller buttons are changed in the launcher, in *Controls*.

### The launcher

`Launcher.exe` (or `play.cmd`) opens it. You choose your disc, it prepares the game once (extracts
the disc, translates it and compiles it) and you play. Everything it sets is also in the game's F10
menu ([launcher/README.md](launcher/README.md)).

| | |
|---|---|
| ![Ready to play](docs/images/launcher-ready-en.png) | ![The discs](docs/images/launcher-discs-en.png) |
| ![Options](docs/images/launcher-options-en.png) | ![Mods](docs/images/launcher-mods-en.png) |
| ![Keys](docs/images/launcher-controls-en.png) | ![Pairing a real Wii Remote](docs/images/launcher-wii-en.png) |

### How to play

What you need: Windows 10 or 11, your disc as an image (`.rvz`, `.iso`, `.wbfs`, `.wia`, `.ciso`
or `.gcz`) or as a folder extracted by Dolphin, and about 6 GB free.

1. Get a package. Until there is a release, it is built by this repository's GitHub workflows,
   *Windows x64 package* or *Windows ARM64 package* (run from the Actions tab; in your own copy if you cannot run them here).
2. Unzip it to a short folder, like `C:\TCNB`, not one that OneDrive keeps in sync.
3. Open `play.cmd`, choose your disc, wait for the first preparation (several minutes) and press
   *Play*. The first launch also compiles shaders for a moment.

Settings, saves and logs are in `UserData`. If the game stops, report the message it shows with the
newest file in `UserData/Logs`.

The Linux and macOS packages do not build New Blood yet.

### Second Opinion

The Windows package builds only New Blood. If you also have *Second Opinion*'s disc, European (`RKDP01`)
or USA (`RKDEEB`, only in English), add it in the launcher (*Discs*): it is only extracted, and its operations can then be played inside New
Blood. To play *Second Opinion* itself, use
[its own port](https://github.com/RodoLy/TraumaCenterSORecomp).

### How it is made

- **Function maps**: `config/RK2P01/` for New Blood, matched like the other discs
  ([docs/FUNCTION_MAP.md](docs/FUNCTION_MAP.md)).
- **The native runtime** ([docs/NATIVE_RUNTIME.md](docs/NATIVE_RUNTIME.md)): `wiicompiled/` says
  where the game keeps what WiiCompiled looks for, and `patches/wiicompiled/` adds what it needs.
- **Online play** ([docs/ONLINE_PLAY.md](docs/ONLINE_PLAY.md)): being tested, only
  tried on one PC so far. From the launcher (*Online*) or F10 > Online.

To work on it you need Python 3.11 or newer:

```sh
pip install -r requirements-dev.txt
python3 -m pytest        # needs no game data
```

### Thanks

- [WiiCompiled](https://github.com/patchzyy/wiicompiled), the recompiler and runtime, and
  [aurora](https://github.com/encounter/aurora), its graphics.
- [RodoLy](https://github.com/RodoLy), whose Second Opinion port this is built on.
- [WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC), for the
  deterministic mode's clock and audio.
- [decomp-toolkit](https://github.com/encounter/decomp-toolkit), and Dolphin's signature database.
- The launcher's fonts: Noto Serif Display, Michroma and Barlow Semi Condensed (SIL Open Font
  License).
- Atlus, for the game. This is an unofficial fan project, not affiliated with or endorsed by
  Atlus, Sega or Nintendo.

### License

GPL-3.0 (see [LICENSE](LICENSE)). The license covers this repository's code only; it grants nothing
for the game. The screenshots show the game running on this port and the launcher's page.

The achievements library in `third_party/RecompAchievements` is under its own
[license](third_party/RecompAchievements/LICENSE).

---

## Español

Un port nativo para PC de *Trauma Center: New Blood* (Wii) por recompilación estática: el código
PowerPC del juego se traduce a C++ y se compila para tu computadora, sin emulador, sobre el runtime
de [WiiCompiled](https://github.com/patchzyy/wiicompiled). Nació del
[port de *Trauma Center: Second Opinion*](https://github.com/RodoLy/TraumaCenterSORecomp).

> **Versión de prueba temprana.** New Blood arranca, llega a la pantalla de título y entra a su
> historia y sus operaciones en Windows. No se han jugado todas las operaciones, así que puede tener
> detalles; los reportes con el registro más nuevo son bienvenidos. Todavía no hay un release para
> descargar (ver [Cómo jugar](#cómo-jugar)).

**Este repositorio no contiene datos del juego.** Necesitas tu propio disco: *Trauma Center: New
Blood* europeo (y de Australia), ID `RK2P01`, con el juego en inglés, francés, alemán, español e
italiano. El disco de EE. UU. de New Blood no es compatible. El paquete compila el juego en tu
computadora a partir de tu disco.

### Qué tiene

- **Nativo**: el juego corre como un programa de Windows, con su propio `TraumaCenterNB.exe`.
- **Se juega con el mouse**: el mouse es el puntero del Wii Remote. Solo mouse, mouse y teclas, o
  mouse y control.
- **Dos jugadores**: el mouse y el teclado son del primero; el segundo entra con un control.
- **Un Wii Remote real** también sirve, emparejado desde el launcher.
- **16:9**, como lo dibuja el juego en una tele ancha.
- **Textos acordes a tus controles**: las instrucciones del juego hablan del mouse, el teclado o el
  control en lugar del Wii Remote.
- **Inicio rápido** (F10 > Mods): ve directo a cualquier operación, eligiendo la partida, la
  dificultad, el cirujano y el número de jugadores.
- **Las cirugías de Second Opinion en cooperativo** (en pruebas): con su disco también en el
  launcher, un botón en la pantalla de episodios las muestra. Ver [los detalles](docs/SECOND_OPINION_IN_NEW_BLOOD.md#español).
- **Opciones de comodidad**, todas apagadas al principio: saltar las pantallas del inicio y la
  película de apertura, ofrecer saltar la historia también la primera vez, saltar texto, mantener el
  clic para leer, o avanzar solo cuando termina la voz.
- **Un launcher** para elegir el disco, preparar el juego y cambiar sus opciones, controles y mods.

### Controles

- **Apuntar**: mueve el mouse.
- **Menús y diálogos**: clic izquierdo.
- **Elegir herramienta**: clic en ella, en el anillo de abajo a la izquierda (o las teclas 1 a 8 en
  *Mouse + teclas*).
- **Usar la herramienta**: clic izquierdo, o mantenerlo y arrastrar. En *Mouse + teclas*, Espacio
  hace lo mismo.
- **Healing Touch**: mantén el clic derecho y dibuja.
- **Pausa**: el botón lateral de atrás del mouse, o P.

Lo que en el Wii se hace moviendo los controles:

| En el Wii | Solo mouse | Mouse y teclas |
|---|---|---|
| Desfibrilador: colocar las paletas | Mantén los dos botones y mueve el mouse hacia adelante | R |
| Desfibrilador: la descarga | Mantén el clic derecho | Shift izquierdo y Q juntos |
| Girar fragmentos de hueso y tornillos | Mantén el clic izquierdo sobre la pieza y gira la rueda | Mantén Espacio sobre la pieza y mantén Z o X |
| Sacar enchufes | Mantén el clic izquierdo sobre el enchufe, luego también el derecho, y mueve el mouse hacia atrás | Mantén Espacio sobre el enchufe y presiona F |

Las teclas y los botones del control se cambian en el launcher, en *Controles*.

### El launcher

Lo abre `Launcher.exe` (o `play.cmd`). Eliges tu disco, prepara el juego una sola vez (extrae el
disco, lo traduce y lo compila) y juegas. Todo lo que ajusta también está en el menú F10 del juego
([launcher/README.md](launcher/README.md)).

| | |
|---|---|
| ![Listo para jugar](docs/images/launcher-ready-es.png) | ![Los discos](docs/images/launcher-discs-es.png) |
| ![Opciones](docs/images/launcher-options-es.png) | ![Mods](docs/images/launcher-mods-es.png) |
| ![Teclas](docs/images/launcher-controls-es.png) | ![Emparejando un Wii Remote real](docs/images/launcher-wii-es.png) |

### Cómo jugar

Qué necesitas: Windows 10 u 11, tu disco como imagen (`.rvz`, `.iso`, `.wbfs`, `.wia`, `.ciso` o
`.gcz`) o como carpeta extraída con Dolphin, y unos 6 GB libres.

1. Consigue un paquete. Mientras no haya un release, lo compilan los workflows de GitHub de este
   repositorio, *Windows x64 package* o *Windows ARM64 package* (se corren desde la pestaña Actions;
   en tu propia copia si aquí no puedes).
2. Descomprímelo en una carpeta corta, como `C:\TCNB`, que no sea una que OneDrive sincroniza.
3. Abre `play.cmd`, elige tu disco, espera la primera preparación (varios minutos) y presiona
   *Jugar*. La primera vez que abre también compila shaders un momento.

La configuración, las partidas y los registros están en `UserData`. Si el juego se detiene, reporta
el mensaje que muestra con el archivo más nuevo de `UserData/Logs`.

Los paquetes de Linux y macOS todavía no compilan New Blood.

### Second Opinion

El paquete de Windows compila solo New Blood. Si también tienes el disco de *Second Opinion*, europeo
(`RKDP01`) o de EE. UU. (`RKDEEB`, solo en inglés), agrégalo en el launcher (*Discos*): solo se extrae, y sus cirugías se juegan dentro de New
Blood. Para jugar *Second Opinion* completo, usa
[su propio port](https://github.com/RodoLy/TraumaCenterSORecomp).

### Cómo está hecho

- **Mapas de funciones**: `config/RK2P01/` para New Blood, emparejado como los otros discos
  ([docs/FUNCTION_MAP.md](docs/FUNCTION_MAP.md)).
- **El runtime nativo** ([docs/NATIVE_RUNTIME.md](docs/NATIVE_RUNTIME.md)): `wiicompiled/` dice
  dónde guarda el juego lo que WiiCompiled busca, y `patches/wiicompiled/` agrega lo que necesita.
- **Juego en línea** ([docs/ONLINE_PLAY.md](docs/ONLINE_PLAY.md)): en pruebas, por ahora
  solo en un mismo PC. Desde el launcher (*En línea*) o F10 > Online.

Para trabajar en él necesitas Python 3.11 o más nuevo:

```sh
pip install -r requirements-dev.txt
python3 -m pytest        # no necesita datos del juego
```

### Gracias

- [WiiCompiled](https://github.com/patchzyy/wiicompiled), el recompilador y runtime, y
  [aurora](https://github.com/encounter/aurora), sus gráficos.
- [RodoLy](https://github.com/RodoLy), sobre cuyo port de Second Opinion está hecho este.
- [WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC), por el reloj
  y el audio del modo determinista.
- [decomp-toolkit](https://github.com/encounter/decomp-toolkit), y la base de firmas de Dolphin.
- Las fuentes del launcher: Noto Serif Display, Michroma y Barlow Semi Condensed (SIL Open Font
  License).
- Atlus, por el juego. Este es un proyecto de fans no oficial, sin relación con Atlus, Sega ni
  Nintendo ni respaldado por ellas.

### Licencia

GPL-3.0 (ver [LICENSE](LICENSE)). La licencia cubre solo el código de este repositorio; no otorga
nada sobre el juego. Las capturas muestran el juego corriendo en este port y la página del
launcher.

La biblioteca de logros de `third_party/RecompAchievements` tiene su propia
[licencia](third_party/RecompAchievements/LICENSE).
