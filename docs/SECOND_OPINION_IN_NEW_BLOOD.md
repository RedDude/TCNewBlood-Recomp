# Second Opinion in New Blood / Second Opinion en New Blood

[Español](#español) · [English](#english)

## Español

**En pruebas.** Las 47 cirugías de los capítulos 1 a 8 de *Second Opinion* se pueden jugar dentro de
*New Blood*, con uno o dos jugadores en la misma PC.

1. Hace falta el disco europeo de Second Opinion (`RKDP01`) en el launcher (*Discos*), además del de New
   Blood. Solo se extrae: el paquete no compila Second Opinion como juego aparte. El de EE. UU. todavía no sirve.
2. En la pantalla de episodios (Episode Select), pulsa el botón **NB** que está debajo de Mode. Pasa a **SO** y
   la lista muestra las cirugías de Second Opinion.
3. Elige el modo y la cirugía. Otra pulsación en el botón vuelve a la lista de New Blood.

También están en F10 > Mods > Quick start, con **SO** delante del nombre.

- Todas están abiertas desde el principio. Sus títulos están en inglés y son nuestros: el disco los trae
  solo como imágenes.
- Los textos son los de Second Opinion, en el idioma del juego. Sus voces no suenan.
- Empiezan sin su reunión previa ni sus escenas, y las hace un cirujano de New Blood, con su Healing Touch.
- Al terminar muestra los resultados de New Blood y vuelve a la lista de episodios. No guarda puntuación
  y deja el progreso como estaba.
- En línea todavía no se pueden elegir, y el botón no aparece.

### Cómo funciona (`patches/wiicompiled/new-blood-second-opinion.patch`)

No se convierte ni se copia ningún archivo: `new_blood_second_opinion.cpp` los lee del disco del jugador
mientras se juega una cirugía. Lo busca en la carpeta `RKDP01/DATA`, junto a la del disco de New Blood, o en la que
`play.ps1` escribe aquí:

```toml
[paths]
second_opinion_root = "D:/juegos/RKDP01/DATA"
```

- El motor es el mismo, y New Blood conserva reglas para los números de episodio de Second Opinion. Por eso
  la cirugía corre con su propio número, escrita en un sitio libre de la tabla de episodios.
- `OPE*.DAT`, `ope*.bm2` y los `.hit` salen del disco de Second Opinion; los modelos, sonidos y objetos, del
  de New Blood.
- La flecha de los textos tiene tres datos en Second Opinion y cuatro en New Blood; se añade el que falta.
- New Blood guarda las áreas con el episodio en hexadecimal en mayúsculas y las busca en minúsculas. Con
  2-11, 3-10 y 4-10 no las encontraba, la cámara quedaba en cero y el juego se detenía. Se corrige solo
  mientras se juega la cirugía.
- 3-6 empieza en Second Opinion con las herramientas ocultas; aquí nunca aparecían, así que empieza con ellas.

### Qué se probó

Dos bots jugaron cada una de las 47 unos 45 segundos y ninguna se cerró ni se detuvo. La victoria se probó
solo con una copia recortada de 8-1. Desde el botón se probó empezar solo y en cooperativo, reintentar, salir
por la pausa, ganar y volver a cada lista. Falta terminar cirugías enteras, usar el Healing Touch y comparar
con el juego original.

## English

**Being tested.** The 47 operations in chapters 1 to 8 of *Second Opinion* can be played inside *New Blood*,
by one or two players at the same PC.

1. You need Second Opinion's European disc (`RKDP01`) in the launcher (*Discs*), as well as New Blood's.
   It is only extracted: the package does not build Second Opinion as a game of its own. The USA disc does not
   work yet.
2. On the Episode Select screen, press the **NB** button below Mode. It changes to **SO** and the list shows
   Second Opinion's operations.
3. Choose the mode and the operation. Pressing the button again goes back to New Blood's list.

They are also in F10 > Mods > Quick start, with **SO** before the name.

- All of them are open from the start. Their titles are in English and are ours: the disc only has them as
  images.
- The texts are Second Opinion's, in the game's language. Its voices are not heard.
- They start without their briefing or scenes, and a New Blood surgeon performs them, with their own Healing
  Touch.
- At the end it shows New Blood's results and goes back to the episode list. It keeps no score, and leaves
  your progress as it was.
- They cannot be chosen online yet, and the button is not shown there.

### How it works (`patches/wiicompiled/new-blood-second-opinion.patch`)

No file is converted or copied: `new_blood_second_opinion.cpp` reads them from the player's disc while an
operation is played. It looks in the `RKDP01/DATA` folder next to New Blood's disc, or in the one
`play.ps1` writes here:

```toml
[paths]
second_opinion_root = "D:/games/RKDP01/DATA"
```

- The engine is the same, and New Blood still has rules for Second Opinion's episode numbers. So the operation
  runs under its own number, written in a free part of the episode table.
- `OPE*.DAT`, `ope*.bm2` and the `.hit` files come from Second Opinion's disc; models, sounds and objects from
  New Blood's.
- The arrow in the texts has three values in Second Opinion and four in New Blood; the missing one is added.
- New Blood stores the areas with the episode in upper-case hexadecimal and looks for them in lower case. In
  2-11, 3-10 and 4-10 it did not find them, the camera was left at zero and the game stopped. This is
  corrected only while the operation is played.
- In Second Opinion, 3-6 starts with the tools hidden; here they never appeared, so it starts with them.

### What was tested

Two bots played each of the 47 for about 45 seconds, and none closed or stopped. Winning was tested only with
a cut-down copy of 8-1. From the button, we tested starting alone and in co-op, retrying, leaving from the pause
menu, winning, and going back to each list. Still to do: finishing whole operations, using the Healing Touch and comparing with
the original game.
