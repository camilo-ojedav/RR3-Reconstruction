# Archivos del juego: resumen de formatos

Compilado de los volcados, inventarios y sesiones de trabajo. Cada afirmación indica su origen cuando no es observación directa.

## Disposición en el dispositivo
`Android/data/com.ea.games.r3_row/files/`

| Ruta | Contenido |
|---|---|
| `.depot/` | Contenido descargado del CDN: `Tracks`, `vehicles`, `gui_assets`, `gui`, `audio`, `data`, `gamemodes`, `Shaders`, `CC_Data`… ≈ 13 GB lógicos |
| `apk/` | `res.zip` (12 MB) extraído + `checksum.md5` (recursos que trae el APK) |
| `doc/` | **Privado**: partidas y perfil (`character.2.dat`, `player_profile.2.dat`, `loadout`, replays…) |
| `mb/` | Puente multijugador (`.mbridge`) |

Dataset de referencia: 47 438 archivos, 6 675 directorios, 13,07 GB (inventario WinDirStat, `reference/files/inventories/`).

## Formatos
| Extensión | Qué es | Origen |
|---|---|---|
| `*.z` (`.dds.z`, `.pvr.z`) | 4 bytes de tamaño + datos zlib → DDS/PVR válido | comprobado (sesión 2026-11-18) |
| `.m3g` | Modelos/escenas (pistas, autos). Legible con `rr3lib` del toolkit: Nordschleife = 1 388 mallas, 1,1 M vértices, 702 k triángulos | sesión 2026-12-01 |
| `.fmc`, `.spline`, `.rr_ai` | Colisión, trazado y datos de IA de pista | nombres; formato **sin documentar** (roadmap #7) |
| `.evt` | Eventos: posiciones de salida, conos… legibles | observado |
| `*.nct` | Contenedor cifrado (RC4, clave fija según el toolkit): `events.dat.nct`, `Tracks/data/*.bin.nct`, `ttk.dat.nct` | toolkit de terceros |
| `.gui` | XML de interfaz **cifrado con RC4** (mismo `nct.read`). 2 291 de 2 388 descifrados a XML; 97 no son XML | sesión 2026-12-01 |
| `asset_list_*.txtCache.txt` | Ver [asset-cache.md](asset-cache.md) | jsonl + inventario |
| `text_<idioma>.txt` | Textos (`gametext`); 38 406 líneas en es/en | sesión |
| `FMASZ1` | Cabecera reconocida por `CC_AssetManager_FinaliseDownloadedAssetFile` (`0x01ddd760`); formato exacto requiere muestras | jsonl |

## Interfaz (GUI)
Los menús están en **datos**, no en código: cada pantalla es un XML que compone piezas reutilizables (`GuiLabel`, `GuiImage`, `GuiImageWithColor`, `GuiButton`, `ImageButton`, cajas de posición/animación). Los textos salen de claves de `gametext.txt`. **La lógica de los botones no está en los XML**: vive en `libRealRacing3.so`. Ejemplo: `DebugRaceSelectScreen.xml` (`BTN_PLAY`, `SCROLL_TRACK`, `SCROLL_MODE`, `SLIDER_LAPS`, `SLIDER_OPPONENTS`), registrada por `FUN_015a6158`; acceso comercial no confirmado.

## Telemetría
Base SQLite de Nimble (`session → context → event`, borrado en cascada). **No** está demostrado que el progreso del jugador se guarde ahí.
