# Second Opinion in New Blood / Second Opinion en New Blood

[Español](#español) · [English](#english)

## Español

**En pruebas.** Las 47 cirugías de los capítulos 1 a 8 de *Second Opinion* se pueden jugar dentro de
*New Blood*, con uno o dos jugadores en la misma PC.

1. Hace falta el disco de Second Opinion, europeo (`RKDP01`) o de EE. UU. (`RKDEEB`), en el launcher (*Discos*), además del de New
   Blood. Solo se extrae: el paquete no compila Second Opinion como juego aparte. El de EE. UU.
   solo trae los textos en inglés; si agregas los dos, se usa el último que elegiste.
2. En la pantalla de episodios (Episode Select), pulsa el botón **NB** que está debajo de Mode. Pasa a **SO** y
   la lista muestra las cirugías de Second Opinion.
3. Elige el modo y la cirugía. Otra pulsación en el botón vuelve a la lista de New Blood.

También están en F10 > Mods > Quick start, con **SO** delante del nombre.

- Todas están abiertas desde el principio. Sus títulos son los oficiales en inglés, copiados a mano de la
  pantalla de episodios: el disco los trae solo como imágenes.
- Los textos son los de Second Opinion, en el idioma del juego. Sus voces no suenan.
- Empiezan sin su reunión previa ni sus escenas, y las hace un cirujano de New Blood, con su Healing Touch.
- Al terminar muestra los resultados de New Blood y vuelve a la lista de episodios. No guarda puntuación
  y deja el progreso como estaba.
- En línea hacen falta los dos discos iguales; si no, el botón se ve gris ([ONLINE_PLAY.md](ONLINE_PLAY.md)).

### Cómo funciona (`patches/wiicompiled/new-blood-second-opinion.patch`)

No se convierte ni se copia ningún archivo: `new_blood_second_opinion.cpp` los lee del disco del jugador
mientras se juega una cirugía. Lo busca en la carpeta `RKDP01/DATA` o `RKDEEB/DATA`, junto a la del disco de New Blood, o en la que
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
- En 1-3 y 1-6 se pedía el frasco azul (antiinflamatorio) y no aparecía: en Second Opinion lo pone la inflamación
  y en New Blood, el guion. Ahora lo pone la inflamación (`new-blood-second-opinion-blue-bottle.patch`).
- Cada texto dice qué personaje habla y con qué gesto. New Blood tiene otra tabla de retratos: salían otras
  personas y, donde no había ninguno, el texto lo esperaba para siempre y la cirugía se quedaba parada. Mientras
  dura una, se usan la tabla y los retratos (`sprite/bustup`) de Second Opinion.
- New Blood tiene una regla solo para 1-1: al volver al cuerpo usa una quinta vista de su archivo de formas. El
  de Second Opinion trae cuatro; la pantalla quedaba negra y el juego se cerraba al ir a vendar. Se añade esa
  vista, igual a la primera (`new-blood-second-opinion-faces-and-views.patch`).

- Los dos discos traen lo mismo salvo textos (22 de 62 archivos cambian un poco) y `OPE304.DAT`: los registros
  son idénticos y están en `0x80290B88` (europeo) y `0x80253360` (EE. UU.) de `main.dol`
  (`new-blood-second-opinion-usa.patch`).

### Qué se probó

Dos bots jugaron cada una de las 47 unos 45 segundos y ninguna se cerró ni se detuvo. La victoria se probó
solo con una copia recortada de 8-1. Desde el botón se probó empezar solo y en cooperativo, reintentar, salir
por la pausa, ganar y volver a cada lista. Con el
disco de EE. UU. un bot jugó unos 50 segundos de 19 cirugías, casi todas de las que cambian. El bot terminó enteras la 1-1 y la 1-2. Falta terminar las demás, usar el Healing Touch y comparar
con el juego original.

## English

**Being tested.** The 47 operations in chapters 1 to 8 of *Second Opinion* can be played inside *New Blood*,
by one or two players at the same PC.

1. You need Second Opinion's disc, European (`RKDP01`) or USA (`RKDEEB`), in the launcher (*Discs*), as well as New Blood's.
   It is only extracted: the package does not build Second Opinion as a game of its own. The USA disc
   only has the texts in English; if you add both, the last one you chose is used.
2. On the Episode Select screen, press the **NB** button below Mode. It changes to **SO** and the list shows
   Second Opinion's operations.
3. Choose the mode and the operation. Pressing the button again goes back to New Blood's list.

They are also in F10 > Mods > Quick start, with **SO** before the name.

- All of them are open from the start. Their titles are the official English ones, copied by hand from the
  episode screen: the disc only has them as images.
- The texts are Second Opinion's, in the game's language. Its voices are not heard.
- They start without their briefing or scenes, and a New Blood surgeon performs them, with their own Healing
  Touch.
- At the end it shows New Blood's results and goes back to the episode list. It keeps no score, and leaves
  your progress as it was.
- Online, both players need the same disc; otherwise the button is grey ([ONLINE_PLAY.md](ONLINE_PLAY.md)).

### How it works (`patches/wiicompiled/new-blood-second-opinion.patch`)

No file is converted or copied: `new_blood_second_opinion.cpp` reads them from the player's disc while an
operation is played. It looks in the `RKDP01/DATA` or `RKDEEB/DATA` folder next to New Blood's disc, or in the one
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
- In 1-3 and 1-6 the blue bottle (anti-inflammatory) was asked for and never appeared: in Second Opinion the
  inflammation puts it there, in New Blood the script does. Now the inflammation does (`new-blood-second-opinion-blue-bottle.patch`).
- Each text says which character speaks and with what expression. New Blood has another table of portraits: other
  people were shown and, where there was none, the text waited for it for ever and the operation stopped. While
  one is played, Second Opinion's table and portraits (`sprite/bustup`) are used.
- New Blood has a rule for 1-1 only: coming back to the body, it uses a fifth view from its file of shapes.
  Second Opinion's has four; the picture went black and the game closed before the bandage. That view is added,
  the same as the first (`new-blood-second-opinion-faces-and-views.patch`).

- Both discs hold the same except for texts (22 of 62 files change a little) and `OPE304.DAT`: the records are
  identical, at `0x80290B88` (European) and `0x80253360` (USA) of `main.dol`
  (`new-blood-second-opinion-usa.patch`).

### What was tested

Two bots played each of the 47 for about 45 seconds, and none closed or stopped. Winning was tested only with
a cut-down copy of 8-1. From the button, we tested starting alone and in co-op, retrying, leaving from the pause
menu, winning, and going back to each list. The bot finished the whole of 1-1 and 1-2. Still to do: finishing the others, using the Healing Touch and comparing with
the original game.
With the USA disc a bot played about 50 seconds of 19 operations, most of them among those that change.
