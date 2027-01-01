# Online play / Juego en línea

[Español](#español) · [English](#english)

## Español

**En pruebas:** dos copias ya juegan juntas por la red, pero solo se probó en una misma PC con una red
simulada. Se abre desde el launcher (*En línea*) o en el juego, con F10 > Online. **No hay rollback.**

Es *lockstep*: cada PC corre el juego entero y solo se envían los controles de cada cuadro. Para
eso dos copias con los mismos controles deben quedar idénticas, así que en este modo
(`patches/wiicompiled/deterministic-timing.patch`):

- El reloj, los retrazos de video, el audio, las alarmas y el Bluetooth emulado siguen un tiempo
  virtual; el tiempo real solo marca el ritmo.
- Los controles de los dos jugadores se leen una vez por cuadro (`Bluetooth::LatchFrameInput`). Ahí
  entran los que llegan por la red.
- El audio se mezcla en el mismo hilo: el hilo aparte escribía en la memoria del juego en un momento
  que dependía de la PC.

En este modo no funciona el avance rápido. Un Wii Remote real juega [de otra forma](#los-wii-remote-reales-patcheswiicompiledonline-real-wii-remotespatch).

`tools/compare_deterministic_runs.py` corre dos copias y compara su memoria cada 60 retrazos.

### El lobby (`patches/wiicompiled/online-lobby.patch`)

1. El jugador 1 abre F10 > Online, pulsa **Create** y le pasa su dirección al otro. El puerto es el UDP 27500
   si no se elige otro.
2. El jugador 2 escribe esa dirección, pulsa **Join** y marca **Ready**.
3. El jugador 1 elige la operación, la dificultad y el cirujano, y pulsa **Start**. El atraso sale del ping.

- Los dos juegos se cierran y se vuelven a abrir en línea, con una carpeta de datos aparte (en la versión
  portátil, `UserData-Online` el jugador 1 y `UserData-Online-2` el 2, para que dos copias abiertas desde la misma
  carpeta no se borren la partida). Las partidas y los ajustes de cada uno no se tocan, y lo jugado en línea no se guarda.
- El idioma, el modo de control y la forma de la imagen son los del jugador 1. Los mods de los dos se apagan.
- Los dos necesitan el mismo paquete y el mismo disco de New Blood: si no, el lobby lo dice y no deja empezar.
  Cada PC compila su propio ejecutable, así que se compara lo que `built-from.txt` dice de él (el disco y el commit
  del paquete) y el tipo de procesador. Uno compilado a mano se compara entero (`online-same-package.patch`).
- La pausa es de los dos: un clic del otro jugador en ese menú también cuenta.
- F10 > Online > **Go back to my own game** vuelve al juego propio.
- En **Start at** se elige si empezar en esa operación o en los menús del juego, como desde el launcher.
- `NB_LOBBY=room:host:<puerto>` o `room:<dirección>:<puerto>` abre el juego con esa ventana ya en la sala
  (`online-lobby-from-launcher.patch`).

### Desde el launcher (`patches/wiicompiled/online-room-before-the-game.patch`)

*En línea* > **Crear** o **Entrar** abre una sala de espera antes de que el juego arranque, con
`NB_LOBBY=direct:host:<puerto>` o `direct:<dirección>:<puerto>`. Cuando están los dos, empieza sola:

- El juego arranca una sola vez, ya sincronizado, y los dos llegan al título.
- La operación, la dificultad y el modo se eligen en las pantallas del propio juego. Las maneja el
  jugador 1, como en el original; el jugador 2 aprieta un botón para conectar su control.
- Se juega con las partidas del jugador 1, que le llegan al otro por la red. Las copias están en
  esas carpetas: lo que se guarde en línea se borra la próxima vez. La selección de episodio empieza en Co-Op.
- La sala usa las imágenes y las letras de la pantalla *Load Data*, leídas del disco (`lobby_room.cpp`).
- **Cancel** o Escape cierra la sala y abre el juego normal.

### Las cirugías de Second Opinion (`patches/wiicompiled/online-second-opinion.patch`)

Se juegan en línea si los dos tienen el mismo disco de Second Opinion: con el botón **NB/SO** de la selección de
episodio o en F10 > Online. Las dos PC se dicen una huella de los archivos que se leen de él. Si uno no lo tiene, o
tiene el de la otra región, el botón se ve gris en las dos y no hace nada; si no lo tiene ninguno, no aparece.

`tools/play_lobby_here.py` hace todo eso con dos copias y un bot en cada una, y comprueba que los dos
operen. Con `--whole-operation` juega hasta que termina la operación, y con `--operation so:1-2` elige cuál.

### El botón SKIP (`patches/wiicompiled/online-skip-button.patch`)

Si los dos entran a la sala con "Directo a la operación" prendido en su propio juego, la partida empieza con él y el
botón **SKIP** sale en la selección de episodio de las dos PC; un toque lo apaga o lo prende para los dos. Si uno no lo
tiene prendido, no sale en ninguna. El cirujano se pregunta la primera vez de cada partida: el último de cada PC no cuenta.

### La red (`patches/wiicompiled/online-lockstep.patch`)

El lobby pone estas variables; también se pueden usar a mano:

```sh
NB_DET=1 NB_NET=listen:7777 TraumaCenterNB.exe          # el jugador 1, que espera
NB_DET=1 NB_NET=192.168.0.5:7777 TraumaCenterNB.exe     # el jugador 2, que entra
```

- Cada jugador usa el mouse y el teclado de su PC, o su Wii Remote. Lo que hace se juega `NB_NET_DELAY` retrazos después
  en las dos (4, unos 67 ms, si no se dice otra cosa; igual en las dos).
- Va por UDP. Cada paquete repite todos los controles que la otra PC no confirmó, así que perder uno no
  traba el juego por sí solo.
- Las dos comparan su memoria sin parar, toda en cerca de un segundo. Si algo difiere, `log.txt` dice
  `DESYNC` y el otro jugador queda quieto, igual que si se va.
- Las dos copias necesitan **el mismo ejecutable, disco, partida guardada, mods y modo de control**.
  El lobby los iguala, salvo el disco, que nada comprueba; a mano nada lo hace, y si difieren se ve como
  `DESYNC`.
- Nada de una sola PC puede entrar en la memoria del juego. New Blood también lee los controles de GameCube en cada
  cuadro, que son el teclado y los controles de esa PC: en línea ve que no hay ninguno, o apretar una tecla (como la
  de saltar una escena) daría `DESYNC` (`online-local-pads.patch`).
- No hay cifrado ni servidor: por internet, el jugador 1 tiene que abrir el puerto UDP en su router.
- Cada jugador elige herramientas con un clic en su anillo: el segundo, en el de la derecha
  (`online-second-player-ring.patch`). También con el teclado: WASD, y 1 a 8 en *Mouse + teclas*.
- Un lápiz de tableta mantiene apoyado aunque el cursor de Windows esté fuera de la ventana: antes se soltaba solo
  enseguida y no se podía drenar (`online-pen-held.patch`).

`tools/play_online_here.py` juega con dos copias y un bot en cada una, con atraso, desorden y pérdida
de paquetes, y compara su memoria.

### Los Wii Remote reales (`patches/wiicompiled/online-real-wii-remotes.patch`)

Fuera de línea el juego habla con el control real. En línea los dos juegos hablan siempre con controles emulados, y
el real lo lee cada PC (`bluetooth/real_remote.h`), que lo prepara como lo haría el juego:

- Una vez por cuadro viaja lo que sienten sus sensores: las luces que ve la cámara, los dos acelerómetros, la
  palanca y los botones. El control emulado reporta eso mismo en las dos PC, así que el puntero, el giro y el empujón
  del desfibrilador los sigue calculando el juego. Ocupa lo mismo en la red que los controles del mouse.
- Mientras el Wii Remote de una PC está encendido juega él; si se apaga, juegan el mouse y el teclado. Cada PC
  puede usar algo distinto. La vibración llega al control de cada jugador.
- La sensibilidad y el lugar de la barra de sensores son de cada PC: al juego se le dicen siempre los mismos, porque
  los guarda en su memoria. Por lo mismo, los textos de las instrucciones siguen el modo de control del jugador 1 y
  no nombran los botones del Wii Remote.
- Solo se lee el Nunchuk; otra extensión cuenta como ninguna.

Probado con un control simulado (`tools/play_online_here.py --wii-remote both`), todavía no con uno real.

### Lo que falta para el rollback

Los controles por la red, ya hechos, también le sirven. Falta guardar y restaurar el juego entero en
cada cuadro: no solo su memoria (88 MB), también los hilos del juego, que son *fibers* de Windows con su
propia pila, y el estado del runtime en C++. Y volver a jugar varios cuadros dentro de uno.

El reloj virtual y la parte de audio vienen de
[WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC) (GPL-3.0).

## English

**Being tested:** two copies already play together over the network, but only tried on one PC with a
simulated network. It opens from the launcher (*Online*) or in the game, with F10 > Online. **There is no rollback.**

It is lockstep: each PC runs the whole game and only each frame's controls are sent. Two copies
with the same controls must then stay identical, so in this mode
(`patches/wiicompiled/deterministic-timing.patch`):

- The clock, video retraces, audio, alarms and the emulated Bluetooth follow a virtual time; real time
  only sets the pace.
- Both players' controls are read once per frame (`Bluetooth::LatchFrameInput`). That is where the ones
  arriving from the network go in.
- Audio is mixed on the same thread: the separate one wrote to the game's memory at a moment that
  depended on the PC.

Fast-forward does not work in this mode. A real Wii Remote plays [in another way](#real-wii-remotes-patcheswiicompiledonline-real-wii-remotespatch).

`tools/compare_deterministic_runs.py` runs two copies and compares their memory every 60 retraces.

### The lobby (`patches/wiicompiled/online-lobby.patch`)

1. Player 1 opens F10 > Online, presses **Create** and tells the other their address. The port is UDP 27500
   unless another is chosen.
2. Player 2 types that address, presses **Join** and ticks **Ready**.
3. Player 1 chooses the operation, the difficulty and the surgeon, and presses **Start**. The delay comes from
   the ping.

- Both games close and open again online, with a data folder of their own (in the portable version,
  `UserData-Online` for player 1 and `UserData-Online-2` for player 2, so two copies opened from the same folder do
  not erase each other's save). Each player's saves and settings are not touched, and what is played online is not kept.
- The language, the control mode and the picture's shape are player 1's. Both players' mods are off.
- Both need the same package and the same New Blood disc: otherwise the lobby says so and does not let them start.
  Each PC compiles its own executable, so what is compared is what `built-from.txt` says of it (the disc and the
  package's commit) and the kind of processor. One built by hand is compared whole (`online-same-package.patch`).
- The pause is shared: a click from the other player in that menu counts too.
- F10 > Online > **Go back to my own game** goes back to one's own game.
- **Start at** says whether to begin in that operation or in the game's own menus, as from the launcher.
- `NB_LOBBY=room:host:<port>` or `room:<address>:<port>` opens the game with that window already in the room
  (`online-lobby-from-launcher.patch`).

### From the launcher (`patches/wiicompiled/online-room-before-the-game.patch`)

*Online* > **Create** or **Join** opens a waiting room before the game starts, with
`NB_LOBBY=direct:host:<port>` or `direct:<address>:<port>`. Once both are there it begins by itself:

- The game starts only once, already in step, and both reach the title.
- The operation, the difficulty and the mode are chosen in the game's own screens. Player 1 handles them, as in
  the original; player 2 presses a button to connect their remote.
- It is played with player 1's saves, which reach the other over the network. The copies are in
  those folders: what is saved online is erased the next time. The episode screen starts at Co-Op.
- The room uses the pictures and letters of the *Load Data* screen, read from the disc (`lobby_room.cpp`).
- **Cancel** or Escape closes the room and opens the usual game.

### Second Opinion's operations (`patches/wiicompiled/online-second-opinion.patch`)

They can be played online if both have the same Second Opinion disc: with the **NB/SO** button of the episode
screen or in F10 > Online. The two PCs tell each other a fingerprint of the files read from it. If one does not have
it, or has the other region's, the button is grey on both and does nothing; if neither has it, it is not shown.

`tools/play_lobby_here.py` does all of it with two copies and a bot in each, and checks that both operate.
With `--whole-operation` it plays until the operation ends, and `--operation so:1-2` says which.

### The SKIP button (`patches/wiicompiled/online-skip-button.patch`)

If both come into the room with "Straight to the operation" on in their own games, the online game starts with it and
the **SKIP** button is on the episode screen of both PCs; a press turns it off or on for both. If one of them has it off,
neither sees it. The surgeon is asked for the first time in each online game: the last one of each PC does not count.

### The network (`patches/wiicompiled/online-lockstep.patch`)

The lobby sets these variables; they can also be used by hand:

```sh
NB_DET=1 NB_NET=listen:7777 TraumaCenterNB.exe          # player 1, who waits
NB_DET=1 NB_NET=192.168.0.5:7777 TraumaCenterNB.exe     # player 2, who joins
```

- Each player uses the mouse and keyboard of their PC, or their Wii Remote. What they do is played `NB_NET_DELAY` retraces
  later on both (4, about 67 ms, unless told otherwise; the same on both).
- It goes over UDP. Each packet repeats all the controls the other PC has not confirmed, so losing one
  does not stop the game by itself.
- Both compare their memory all the time, all of it in about a second. If anything differs, `log.txt`
  says `DESYNC` and the other player stays at rest, the same as when they leave.
- Both copies need **the same executable, disc, save file, mods and control mode**. The lobby makes them
  equal, except the disc, which nothing checks; by hand nothing does, and a difference shows as `DESYNC`.
- Nothing of one PC alone may enter the game's memory. New Blood also reads the GameCube controllers every frame,
  which are that PC's keyboard and controllers: online it sees none, or pressing a key (such as the one that skips a
  scene) would give a `DESYNC` (`online-local-pads.patch`).
- There is no encryption and no server: over the internet, player 1 has to open the UDP port on their router.
- Each player picks tools with a click in their ring: the second, in the one on the right
  (`online-second-player-ring.patch`). Also with the keyboard: WASD, and 1 to 8 in *Mouse + keys*.
- A tablet's pen stays held even with Windows' own cursor outside the window: it used to let go by itself at once, so
  nothing could be drained (`online-pen-held.patch`).

`tools/play_online_here.py` plays with two copies and a bot in each, with lag, reordering and lost
packets, and compares their memory.

### Real Wii Remotes (`patches/wiicompiled/online-real-wii-remotes.patch`)

Offline the game talks to the real remote. Online both games always talk to emulated ones, and each PC reads its
real remote (`bluetooth/real_remote.h`), which it sets up as the game would:

- Once a frame, what its sensors feel travels: the lights the camera sees, both accelerometers, the stick and the
  buttons. The emulated remote reports just that on both PCs, so the pointer, the twist and the defibrillator's push
  are still worked out by the game. It takes as much of the network as the mouse's controls.
- While a PC's Wii Remote is on, it plays; when it goes off, the mouse and keyboard do. Each PC can use something
  different. The rumble reaches each player's own remote.
- The sensitivity and the sensor bar's place are each PC's own: the game is always told the same ones, because it
  keeps them in its memory. For the same reason the instructions' texts follow player 1's control mode and do not
  name the Wii Remote's buttons.
- Only the Nunchuk is read; another extension counts as none.

Tried with a simulated remote (`tools/play_online_here.py --wii-remote both`), not with a real one yet.

### What rollback still needs

The controls over the network, now done, serve it too. What is missing is saving and restoring the whole
game every frame: not only its memory (88 MB), also the game's threads, which are Windows fibers with
their own stacks, and the runtime's C++ state. And playing several frames again within one.

The virtual clock and the audio part come from
[WarioRecomp](https://github.com/santiagovalencia109/Wario-Land-Shake-It-Native-PC) (GPL-3.0).
