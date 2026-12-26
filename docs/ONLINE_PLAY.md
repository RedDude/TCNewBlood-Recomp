# Online play / Juego en línea

[Español](#español) · [English](#english)

## Español

**Todavía no hay juego en línea.** Lo que hay es su base: el modo determinista, apagado salvo que se
pida con la variable de entorno `NB_DET`.

El plan es *lockstep*: cada PC corre el juego entero y solo se envían los controles de cada cuadro. Para
eso dos copias con los mismos controles deben quedar idénticas, así que en este modo
(`patches/wiicompiled/deterministic-timing.patch`):

- El reloj, los retrazos de video, el audio, las alarmas y el Bluetooth emulado siguen un tiempo
  virtual; el tiempo real solo marca el ritmo.
- Los controles de los dos jugadores se leen una vez por cuadro (`Bluetooth::LatchFrameInput`). Ahí
  entrarán los que lleguen por la red.
- El audio se mezcla en el mismo hilo: el hilo aparte escribía en la memoria del juego en un momento
  que dependía de la PC.

En este modo no funcionan los Wii Remote reales ni el avance rápido.

`tools/compare_deterministic_runs.py` corre dos copias y compara su memoria cada 60 retrazos.

El reloj virtual y la parte de audio vienen de
[WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC) (GPL-3.0).

## English

**There is no online play yet.** What exists is its base: the deterministic mode, off unless the
`NB_DET` environment variable asks for it.

The plan is lockstep: each PC runs the whole game and only each frame's controls are sent. Two copies
with the same controls must then stay identical, so in this mode
(`patches/wiicompiled/deterministic-timing.patch`):

- The clock, video retraces, audio, alarms and the emulated Bluetooth follow a virtual time; real time
  only sets the pace.
- Both players' controls are read once per frame (`Bluetooth::LatchFrameInput`). That is where the ones
  arriving from the network will go in.
- Audio is mixed on the same thread: the separate one wrote to the game's memory at a moment that
  depended on the PC.

Real Wii Remotes and fast-forward do not work in this mode.

`tools/compare_deterministic_runs.py` runs two copies and compares their memory every 60 retraces.

The virtual clock and the audio part come from
[WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC) (GPL-3.0).
