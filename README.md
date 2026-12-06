# NG4 UI Recolor

| Original | NG4 UI Recolor |
|---|---|
| ![](screenshots/welcome-screen-original.jpg) | ![](screenshots/welcome-screen.jpg) |

*Versión en español más abajo.*

## English

**NG4 UI Recolor** lets you change the red interface of **Ninja Gaiden 4** to any color you like.

### What it does
- Recolors menus, HUD, animations, tutorial prompts and the game logo with the color you choose.
- Keeps the shading: bright reds become bright tones of your color, dark reds become dark tones.
- Always included: menu particles, weapon and ninpo icons, enemy lock-on marker (the gold one for large
  enemies is kept), side-mission NPC portraits and enemy thumbnails. Gameplay alerts, the player's damage and
  low-health warning and the Bloodraven form icons keep their original red.
- Optional, on by default: intro cinematics and logo, items and accessories (this changes part of the icon
  artwork).
- Optional, off by default: boss health bars and character concept art (applying can take several minutes).
- Shows a preview before applying.

### Download
Get `NG4 UI Recolor.exe` from the [Releases](https://github.com/benjagallarreta/NG4-UI-Recolor/releases) page
or from Nexus Mods (https://www.nexusmods.com/ninjagaidenfour/mods/128).

### How to use it
1. Close the game.
2. Open `NG4 UI Recolor.exe`. Nothing is installed.
3. Pick a color and click **Apply color**.
4. Start the game.

Applying with character art on takes about 3 minutes and adds about 180 MB to the game files.
The first time, the tool saves a copy of the original game files (about 600 MB) next to the exe.
To go back to the original red, click **Restore originals**.

### Good to know
- Keep the exe in its own folder: the backup and your settings are saved next to it. To move it,
  move the whole folder. A copy of the exe on its own starts from scratch and makes a new backup.
- If the game is not found automatically, choose its folder with **Browse...**.
- Tested on the Steam version. Other versions have not been tested yet: if you try one, let us know.
- After a game update, use *Verify integrity of game files* in Steam, delete the `backup` folder
  and apply your color again.
- Some antivirus programs may warn about the exe: it is not digitally signed and it is packaged with
  PyInstaller, which often causes false positives. The full source code is in this repository, and you
  can check the [VirusTotal scan](https://www.virustotal.com/gui/file/f66c29a91c00bf5fa4a90359699466d5d87a00e24ac711cb432a2f35952c0d4a) of v1.1 or build the exe yourself.

### Build from source
Requires Windows and Python 3 (only the standard library is used at runtime).
```
pip install pyinstaller
python build_exe.py
```
The exe is created in `dist\`. You can also run the tool without building it: `python src\gui.py`.

Unofficial fan mod, not affiliated with Koei Tecmo or Team NINJA.

---

## Español

**NG4 UI Recolor** te permite cambiar el rojo de la interfaz de **Ninja Gaiden 4** por el color que quieras.

### Qué hace
- Cambia el color de menús, HUD, animaciones, botones de los tutoriales y el logo del juego.
- Respeta el sombreado: los rojos vivos pasan a tonos vivos de tu color y los oscuros, a tonos oscuros.
- Siempre incluido: partículas de los menús, iconos de armas y ninpo, marcador de fijado de enemigos (el dorado de
  los enemigos grandes se conserva), fotos de los NPC de las misiones secundarias y miniaturas de enemigos. Las
  alertas de gameplay, el daño y el aviso de poca vida del jugador y los iconos de la forma Cuervo de Sangre
  conservan su rojo original.
- Opcional, activado por defecto: cinemáticas de la intro y logo, ítems y accesorios (cambia parte del dibujo de
  los iconos).
- Opcional, desactivado por defecto: barras de vida de los jefes y arte conceptual de los personajes (aplicar puede
  tardar varios minutos).
- Muestra una vista previa antes de aplicar.

### Descarga
Descargá `NG4 UI Recolor.exe` desde la página de [Releases](https://github.com/benjagallarreta/NG4-UI-Recolor/releases)
o desde Nexus Mods (https://www.nexusmods.com/ninjagaidenfour/mods/128).

### Cómo se usa
1. Cerrá el juego.
2. Abrí `NG4 UI Recolor.exe`. No se instala nada.
3. Elegí un color y hacé clic en **Aplicar color**.
4. Abrí el juego.

Aplicar con el arte de los personajes activado tarda unos 3 minutos y agrega unos 180 MB a los archivos del juego.
La primera vez, la herramienta guarda una copia de los archivos originales del juego (unos 600 MB)
junto al exe. Para volver al rojo original, hacé clic en **Restaurar originales**.

### Para tener en cuenta
- Dejá el exe en su propia carpeta: la copia de seguridad y tu configuración se guardan junto a él.
  Para moverlo, mové la carpeta entera. Una copia suelta del exe empieza de cero y crea otra copia de seguridad.
- Si el juego no se detecta solo, elegí su carpeta con **Buscar...**.
- Probado en la versión de Steam. Las demás versiones todavía no se probaron: si lo usás en otra, contanos.
- Después de una actualización del juego, usá *Verificar integridad de los archivos* en Steam, borrá
  la carpeta `backup` y volvé a aplicar tu color.
- Algunos antivirus pueden advertir sobre el exe: no tiene firma digital y está empaquetado con
  PyInstaller, que suele dar falsos positivos. El código fuente completo está en este repositorio, y podés
  ver el [análisis de VirusTotal](https://www.virustotal.com/gui/file/f66c29a91c00bf5fa4a90359699466d5d87a00e24ac711cb432a2f35952c0d4a) de la v1.1 o compilar el exe vos mismo.

### Compilar desde el código
Requiere Windows y Python 3 (en ejecución solo se usa la biblioteca estándar).
```
pip install pyinstaller
python build_exe.py
```
El exe se genera en `dist\`. También podés usar la herramienta sin compilarla: `python src\gui.py`.

Mod no oficial, sin relación con Koei Tecmo ni Team NINJA.

---

## Screenshots / Capturas

| Original | NG4 UI Recolor |
|---|---|
| ![](screenshots/gameplay-original.jpg) | ![](screenshots/gameplay.jpg) |
| ![](screenshots/equipamiento-original.jpg) | ![](screenshots/equipamiento.jpg) |
| ![](screenshots/training-menu-original.jpg) | ![](screenshots/training-menu.jpg) |
| ![](screenshots/tutorial-original.jpg) | ![](screenshots/tutorial.jpg) |

![](screenshots/launcher.png)
