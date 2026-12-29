# Test bot / Bot de pruebas

[Español](#español) · [English](#english)

## Español

Un bot que juega *New Blood* para saber si el juego se cierra, se congela o deja de ser determinista
(ver [ONLINE_PLAY.md](ONLINE_PLAY.md)). Mueve los Wii Remote emulados en `Bluetooth::LatchFrameInput`,
por donde entran los controles del jugador, y nunca escribe en la memoria del juego.

```sh
python tools/play_with_bot.py --game <carpeta del juego> --seeds 1 2 3 --operation 1-2 --replay
```

- Cada semilla es una partida distinta, siempre la misma. Dos copias la juegan y su memoria debe coincidir;
  `--replay` juega además los controles grabados, sin el bot. `--players 2` usa los dos controles.
- Cada copia deja `log.txt` y `recording.txt`, que `NB_DET_SCRIPT` vuelve a jugar.
- Hace lo que pide el guion de la operación. Lee de la memoria las heridas que el guion puso en el
  paciente, la incisión, la membrana, los frascos y las herramientas permitidas (`test_bot_eyes.h`).
- Qué necesita cada tipo de herida está en `Needs` (`test_bot.h`). Sale de lo que dice la asistente en
  `operation/lang/eng/msg_ope.pak` y de las herramientas que acepta el código de cada tipo. El bot no lee
  el texto mientras juega, así que el idioma no importa.
- Con un tipo que no conoce (casi todos los jefes, el corazón, los rompecabezas) prueba cada herramienta.
  Seis de cada cien acciones son al azar, como un jugador que se equivoca.
- La sutura sale del tamaño y la rotación de la herida: la memoria guarda sus dos puntas, y el largo decide
  cuántas puntadas y de qué ancho, con la misma cuenta que hace el juego para la nota (0x801AA39C).
- `log.txt` dice qué herida apareció, cuál se fue y qué hizo el bot en cada momento.
- Visto en el juego: cortes, rasguños, sangre, quemar tumores pequeños, sacar un tumor, la membrana, los
  fragmentos de hueso, la incisión, el antiinflamatorio, el desfibrilador y el final (sutura, gel y venda).
  Falta ver en el juego: enderezar el hueso y volver a armarlo, los remedios de las demás operaciones y
  cerrar los cortes anchos.
- La línea para cortar un tumor no mide lo mismo en todas las operaciones: el bot prueba una vuelta pequeña
  y una grande, por turnos.
- **No prueba rollback, porque no existe todavía.** Cuando exista, los cuadros repetidos deben usar los
  controles guardados y no preguntarle otra vez al bot, cuyo estado no está en la memoria del juego.

## English

A bot that plays *New Blood* to find out whether the game closes, freezes or stops being deterministic
(see [ONLINE_PLAY.md](ONLINE_PLAY.md)). It moves the emulated Wii Remotes at
`Bluetooth::LatchFrameInput`, where a player's controls go in, and never writes to the game's memory.

```sh
python tools/play_with_bot.py --game <folder of the game> --seeds 1 2 3 --operation 1-2 --replay
```

- Each seed is a different play, always the same one. Two copies play it and their memory must match;
  `--replay` also plays the recorded controls, without the bot. `--players 2` uses both remotes.
- Each copy leaves `log.txt` and `recording.txt`, which `NB_DET_SCRIPT` plays again.
- It does what the operation's script asks for. It reads from memory the wounds the script put on the
  patient, the incision, the membrane, the bottles and the tools allowed (`test_bot_eyes.h`).
- What each type of wound needs is in `Needs` (`test_bot.h`). It comes from what the assistant says in
  `operation/lang/eng/msg_ope.pak` and from the tools the code of each type takes. The bot does not read
  the text while it plays, so the language does not matter.
- With a type it does not know (most bosses, the heart, the puzzles) it tries every tool. Six of each
  hundred actions are by chance, as a player who gets it wrong.
- The sutures follow the size and the turn of the wound: the memory keeps its two ends, and the length
  decides how many stitches and how wide, by the same count the game marks them with (0x801AA39C).
- `log.txt` says which wound came out, which is gone and what the bot did at each moment.
- Seen in the game: lacerations, scratches, blood, burning small tumors, removing a tumor, the membrane,
  the bone fragments, the incision, the anti-inflammatory, the defibrillator and the end (sutures, gel and
  bandage). Not seen in the game yet: turning the bent bone and putting it back together, the medicines of
  the other operations and closing wide wounds.
- The line to cut a tumor along is not the same size in every operation: the bot tries a small turn and a
  wide one, by turns.
- **It does not test rollback, which does not exist yet.** Once it does, repeated frames must use the
  saved controls and not ask the bot again, since its state is not in the game's memory.
