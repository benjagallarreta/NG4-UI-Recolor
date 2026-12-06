"""Motor del mod: recolorea layouts, animaciones, textos y texturas de la UI.

Parte siempre de la copia original: trunca @patch_image0.dat, agrega al final los assets
recoloreados y reescribe @patch_image0.csv para que apunten a ellos.
"""
import sys, os, re, json, struct, hashlib, collections, shutil, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gdef, texlib, bc, curves, colormap
from i18n import t

# Datos del programa al ejecutar desde el codigo: NG4_UI_Recolor_App junto al repo (o NG4_APP_DIR)
REPO_DIR = os.path.dirname(HERE)
DEFAULT_APP_DIR = os.environ.get("NG4_APP_DIR") or os.path.join(os.path.dirname(REPO_DIR), "NG4_UI_Recolor_App")
DEFAULT_BACKUP = os.path.join(DEFAULT_APP_DIR, "backup")

# Texturas de UI con rojo horneado (prefijo de GUID -> descripcion)
TEXTURES = {
    "d14ca148": "fondo rojo del título (title_0001/0002)",
    "a4722d74": "barra (archive)",
    "7e46c65c": "líneas diagonales (hud_0055, menu_0084/85)",
    "b9b5d39a": "iconos de armas (wpn_menu)",
    "79956c0a": "arte lineal de armas (wpn_get_l)",
    "7af39a52": "botones del título (title_01_btn)",
    "ed3c08f5": "piezas HUD (hud_06_prts)",
    "fda86ee3": "selección archivo (archive_01_btn_sel)",
    "94f7f463": "diagramas de control (menu_07_cnt)",
    "a5b09677": "botones de menú (menu_04_btn)",
    "4f4dfe35": "animaciones de menú (menu_05_anm)",
    "52411d21": "HUD objetivos/marcadores (hud_01)",
    "a7b1bd32": "fondo HUD (hud_0060)",
    "82258413": "botones del título 2 (title_03_btn)",
    "5e888aa0": "fondos/barras comunes (core_02_bg)",
    "2508ec27": "iconos menu_10",
    "595d2f60": "fondos de menú (menu_03_bg)",
    "8451ea51": "líneas de velocidad (menu_1011)",
    "90247c70": "HUD habilidades (hud_03_aby)",
    "1c604ba2": "HUD habilidades (hud_02_aby)",
    "f8ec12b5": "fondos de menú (menu_02_bg)",
    "624d9d89": "líneas (menu_0142)",
    "b066d976": "marco (menu_1010)",
    "9da07fff": "líneas (archive_0050)",
    "6332ddc2": "marco (hud_0060)",
    "ca2de698": "cabeceras (core_01_hdd)",
    "8db202da": "iconos del selector de armas / emblemas de ninpo (hud_0150/0151/0156)",
    "53d31b0c": "botón 'pulsar' y piezas del logo de la pantalla de título (title_04_*)",
    "0eb60f0b": "logo de Ninja Gaiden 4 (GAIDEN y el 4)",
    "e16d1b93": "símbolos que caen en el fondo de los menús (partícula, MainTexture)",
    "6bda9d75": "fotos de los NPC de las misiones secundarias (char_nnm)",
    "62f8add8": "iconos de ítems y categorías (item_icon, itm_ctg)",
    "e314ee05": "iconos de accesorios (item_icon)",
    "3d270311": "arte lineal de armas (wpn_get_l_10/11)",
    "def1cd01": "iconos de la UI (ui_icon)",
    "bfd6c726": "pantalla de rangos y resultados (menu_08)",
    "399890ce": "sellos del modo foto (stmp_icon)",
    "304e16f8": "miniaturas de enemigos (char_thum)",
    "1462343f": "miniaturas de enemigos 2 (char_thum)",
    "1124e5bd": "miniaturas de enemigos de Rengoku (char_rengoku_thum)",
}

# Texturas que la UI carga por nombre desde sus tablas de assets (HUD, CORE, TITLE, TTR)
ASSET_TABLES = ("b5cd7c66", "e3c6f4ca", "20fb558d", "c93f24f4")
TABLE_TOKEN_RE = re.compile(rb"[A-Za-z0-9_.\-]{3,}")
GUID_DIR_RE = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{8}){3}$")
NAMED_TEXTURES = (
    (re.compile(r"^photo_stmp_"), "sellos del modo foto a tamaño completo (photo_stmp)"),
    (re.compile(r"^photo_frm_"), "marcos del modo foto (photo_frm)"),
    (re.compile(r"^item_getbg_"), "fondo de ítem obtenido (item_getbg)"),
    (re.compile(r"^TTR_SYS_IMG_"), "imágenes de los tutoriales (TTR_SYS_IMG)"),
)
# Arte de los personajes (opcion recolor_art): tiras de cada personaje jugable y enemigo
ART_NAME_RE = re.compile(r"^char_(tex|skin)_")
ART_DESC = "arte de los personajes (char_tex, char_skin)"
ART_TEXTURES = {"9da07fff", "624d9d89"}                       # Yakumo: tambien referenciadas por layouts

# Emblemas de rango: conservan su color original
RANK_ATLAS = "bfd6c726"
RANK_SPRITES = re.compile(r"^menu_08_rank_mark_")

# Iconos de los textos (tutoriales, lista de movimientos y habilidades): vienen en pares forma normal (azul) /
# forma Cuervo de Sangre (rojo): 007/008 el cuervo, 009/010 y las armas 021/022 ... 033/034. Los rojos conservan
# su color original para que las dos formas se sigan distinguiendo (el azul tampoco cambia)
UI_ICON_ATLAS = "def1cd01"
BLOODRAVEN_ICONS = re.compile(r"^ui_icon_0(08|10|2[2468]|3[024])\.tif$")

# Simbolos que caen en el fondo de los menus (opcion recolor_particles)
PARTICLE_TEXTURES = {"e16d1b93"}

# Fotos de NPC y miniaturas de enemigos (opcion recolor_photos) e iconos de items (opcion recolor_items)
PHOTO_TEXTURES = {"6bda9d75", "304e16f8", "1462343f", "1124e5bd"}
ITEM_TEXTURES = {"62f8add8", "e314ee05"}

# Marcadores de fijado: hud_0005 rojo, enemigos comunes (opcion recolor_markers); hud_0004 dorado, enemigos
# grandes, siempre original (comparte con el rojo las piezas loc2_08/09, que siguen al rojo)
MARKER_LAYOUTS = {"hud_0005"}
GOLD_MARKER_LAYOUT = "hud_0004"
MARKER_ATLAS = "52411d21"
MARKER_SPRITES = re.compile(r"^hud_01_loc[23]_")
GOLD_MARKER_SPRITES = re.compile(r"^hud_01_loc3_")          # con el dorado horneado en la textura

# Viñeta de poca vida del jugador (opcion recolor_damage)
DAMAGE_LAYOUTS = {"hud_0080"}

# Barra de vida del jugador (hud_0102): fondos, contorno y piezas van al color elegido; conservan su color
# el relleno verde (gauge_tex 4AFFB4) y, segun la opcion recolor_damage, el tramo de daño (gauge_tex FF4C61)
# y el destello al recibir golpes (curvas)
PLAYER_LAYOUT = "hud_0102"
PLAYER_FILL_COLOR = (0x4A, 0xFF, 0xB4)

# Barra de vida de jefes (opcion recolor_boss, desactivada: quedan con sus colores originales): hud_0070 (relleno celeste, contorno, fondos) e hud_0071 (indicadores de fase).
# Todos sus colores (rojos, celestes, azules, verdes) van al color elegido, salvo el tramo de daño
# (gauge_tex FF4C61), que sigue la opcion recolor_damage
BOSS_LAYOUTS = {"hud_0070", "hud_0071"}
BOSS_DAMAGE_COLOR = (0xFF, 0x4C, 0x61)
BOSS_ATLAS = "1c604ba2"
BOSS_SPRITES = re.compile(r"^hud_02_bss[23]_")

# Alertas de gameplay (opcion keep_alerts): aviso de ataque (emrg4/emrg5) e icono de deteccion (eye)
ALERT_LAYOUTS = {"hud_0028", "hud_0029", "hud_0031", "hud_0032", "hud_0076"}
ALERT_SPRITES = re.compile(r"^hud_02_(emrg4|emrg5|eye)_")
ALERT_ATLAS = "1c604ba2"

# Intro y aparicion del titulo (opcion keep_intro); el boton "pulsar" (title_04_psh_*) siempre se recolorea
INTRO_LAYOUTS = {"title_0033"}
INTRO_SPRITES = re.compile(r"^title_04_(?!psh_)")
INTRO_CURVE_LAYOUTS = {"title_0001", "title_0002", "hud_9001", "hud_a080"}
INTRO_TEXTURES = {"d14ca148"}

# Logo "GAIDEN 4" (opcion recolor_logo): textura completa y piezas animadas en TITLE_ATLAS
LOGO_TEXTURE = "0eb60f0b"
LOGO_SPRITES = re.compile(r"^title_04_(lg_eff_\d+|lg_\d+|ng_\d+)\.tif$")

# Atlas donde solo se recolorean ciertos sprites: armas (wpn_*) y ninpo (nnp_*); en el titulo, "pulsar"
SHARED_ATLAS = "8db202da"
TITLE_ATLAS = "53d31b0c"
TITLE_BUTTON_SPRITES = re.compile(r"^title_04_psh_")

# Colores de texto en Data.bin: etiquetas <COLOR:..> (tutoriales, creditos) y estilos de texto
TEXT_DATA = {
    "64cac02d": ("tags", "etiquetas de color del texto (tutoriales, créditos)"),
    "e46e6bbb": ("style", "estilo de texto con acento rojo"),
    "22de56ab": ("style", "estilo de texto con acento rojo"),
}
TAG_RE = re.compile(rb"<COLOR:\w+>\x00", re.S)
STYLE_OBJ_RE = re.compile(rb"i\x00\x00\x00\x08\x00\x00\x00\x00\x00\x00\x00H\x00\x00\x00", re.S)


def named_textures(entries, by_guid, arc_of, rules):
    """Devuelve {prefijo de GUID: descripcion} de las texturas de las tablas cuyo nombre cumple una regla."""
    keys = {}
    for path in entries:
        d = path.split("/")[-2]
        if GUID_DIR_RE.match(d):
            keys[b"".join(struct.pack("<I", int(x, 16)) for x in d.split("-"))] = d[:8]
    out = {}
    for pre in ASSET_TABLES:
        e = by_guid.get(pre)
        f = next((x for x in e["files"] if x[0] == "AssetTable.bin"), None) if e else None
        if f is None:
            continue
        tab = texlib.read_entry_blob(e, arc_of(e))[f[2]:f[2] + f[3]]
        for i in range(len(tab) - 15):
            g = keys.get(tab[i:i + 16])
            if g is None:
                continue
            names = TABLE_TOKEN_RE.findall(tab[max(0, i - 90):i])
            name = names[-1].decode() if names else ""
            for rx, desc in rules:
                if rx.match(name):
                    out[g] = desc
                    break
    return out


def recolor_text_tags(buf, start, end, mapper):
    """Recolorea el color de cada etiqueta <COLOR:xx> de la tabla de etiquetas."""
    n = 0
    for m in TAG_RE.finditer(buf, start, end):
        i = m.end()
        new = mapper(*buf[i:i + 3])
        if new is not None:
            buf[i:i + 3] = bytes(new); n += 1
    return n


def recolor_text_styles(buf, start, end, mapper):
    """Recolorea el color (campo 5) de cada estilo de texto."""
    n = 0
    for m in STYLE_OBJ_RE.finditer(buf, start, end):
        s = m.start()
        nf = struct.unpack_from("<I", buf, s + 4)[0]
        fields = dict(struct.unpack_from("<II", buf, s + 8 + 8 * k) for k in range(nf))
        i = s + fields[5]
        new = mapper(*buf[i:i + 3])
        if new is not None:
            buf[i:i + 3] = bytes(new); n += 1
    return n


NEVER = re.compile(r"(?!)")
NAME_RE = re.compile(rb"Name\x00.{4}([ -~]+?)\x00", re.S)
ATLAS_RE = re.compile(rb"AtlasName\x00.{4}([ -~]*?)\x00", re.S)
COLOR_RE = re.compile(rb"\x08\xb0\xb7\x8a\xff\x99\xad\xd9(.{4})(.{4})(.{4})"
                      rb"(StartColor|EndColor|EdgeColor|ColorStart|ColorEnd|Color2|Color3|Color)\x00", re.S)
IMAGE_PROPS = (b"StartColor", b"EndColor", b"EdgeColor")      # tintes de imagen (respetan KEEP_SPRITES)
PARTICLE_PROPS = (b"ColorStart", b"ColorEnd")                 # emisores de particulas (opcion recolor_particles)
DAT, CSV = "@patch_image0.dat", "@patch_image0.csv"
ALIGN, PAD = 16, b"\x40"


class ModError(Exception):
    """Error con mensaje apto para el usuario."""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest().upper()


def parse_csv(path, arc):
    header, rows = None, {}
    with open(path, "r", encoding="utf-8", newline="") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("header"):
                header = line; continue
            p = line.split(",")
            if len(p) < 8:
                continue
            files = []
            s = p[7].split("/")
            for i in range(0, len(s) - 4, 5):
                if s[i]:
                    files.append((s[i], *map(int, s[i + 1:i + 5])))
            rows[p[0]] = dict(arc=arc, line=p, path=p[0], off=int(p[1]), total=int(p[2]),
                              raw=int(p[3]), comp=int(p[4]), files=files)
    return header, rows


def image_atlas(buf, start, pos):
    """Devuelve el atlas de la imagen a la que pertenece la propiedad en `pos`."""
    t = buf.rfind(b"TextureFile\x00", start, pos)
    if t < 0:
        return None
    m = ATLAS_RE.search(buf, t, pos)
    return m.group(1).decode() if m else None


def recolor(buf, start, end, mapper, stats, keep_sprites=NEVER, keep_stats=None, particles=True):
    """Recolorea los colores fijos de un layout.bin dentro de buf[start:end]."""
    n = 0
    for m in COLOR_RE.finditer(buf, start, end):
        voff, size, nlen = struct.unpack("<III", m.group(1) + m.group(2) + m.group(3))
        if nlen != len(m.group(4)) + 1 or size - voff != 4:
            continue
        if m.group(4) in PARTICLE_PROPS and not particles:
            continue
        i = m.end()
        r, g, b, a = buf[i:i + 4]
        new = mapper(r, g, b)
        if new is None:
            continue
        if m.group(4) in IMAGE_PROPS:
            atlas = image_atlas(buf, start, m.start())
            if atlas and keep_sprites.match(atlas):
                if keep_stats is not None:
                    keep_stats[atlas] += 1
                continue
        buf[i:i + 3] = bytes(new)
        stats[(r, g, b) + tuple(new)] += 1
        n += 1
    return n


def apply(game_dir, target=colormap.WHITE, keep_alerts=True, recolor_weapons=True,
          recolor_ninpo=True, keep_intro=False, recolor_logo=True, recolor_particles=True,
          recolor_markers=True, recolor_photos=True, recolor_items=False, recolor_art=False,
          recolor_damage=False, recolor_boss=False, dry_run=False, backup_dir=DEFAULT_BACKUP, log=print,
          progress=None):
    """Aplica el mod y devuelve un resumen. Lanza ModError ante problemas recuperables."""
    progress = progress or (lambda frac, text: None)
    target = tuple(target)
    assets = os.path.join(game_dir, "Assets")
    orig = os.path.join(backup_dir, "original")
    dat_path, csv_path = os.path.join(assets, DAT), os.path.join(assets, CSV)
    man_path = os.path.join(backup_dir, "manifest.json")
    if not os.path.isfile(csv_path):
        raise ModError(t("No se encontró el juego en: {path}", path=game_dir))
    if not os.path.isfile(man_path) or not os.path.isfile(os.path.join(orig, DAT)):
        raise ModError(t("No se encontró la copia de seguridad en: {path}", path=backup_dir))

    gdef.init(game_dir)
    bc.set_target(target)
    mapper = colormap.mapper(target)
    boss_test = lambda r, g, b: (colormap.is_colored(r, g, b)
                                 and (recolor_damage or (r, g, b) != BOSS_DAMAGE_COLOR))
    boss_mapper = colormap.mapper(target, boss_test)
    player_mapper = colormap.mapper(target, lambda r, g, b: boss_test(r, g, b) and (r, g, b) != PLAYER_FILL_COLOR)
    keep_layouts = ({GOLD_MARKER_LAYOUT} | (ALERT_LAYOUTS if keep_alerts else set()) | (INTRO_LAYOUTS if keep_intro else set())
                    | (MARKER_LAYOUTS if not recolor_markers else set())
                    | (DAMAGE_LAYOUTS if not recolor_damage else set())
                    | (BOSS_LAYOUTS if not recolor_boss else set()))
    # intro original, salvo las piezas del logo si se recolorea el logo
    intro_rx = INTRO_SPRITES.pattern + (f"(?!{LOGO_SPRITES.pattern[len('^title_04_'):]})" if recolor_logo else "")
    sprite_rx = [p for p, on in ((ALERT_SPRITES.pattern, keep_alerts), (intro_rx, keep_intro)) if on]
    keep_sprites = re.compile("|".join(f"(?:{p})" for p in sprite_rx)) if sprite_rx else NEVER
    keep_curves = ((INTRO_CURVE_LAYOUTS if keep_intro else set())
                   | ({PLAYER_LAYOUT} if not recolor_damage else set()))     # destello al recibir golpes
    texture_keep = {RANK_ATLAS: RANK_SPRITES, UI_ICON_ATLAS: BLOODRAVEN_ICONS}
    # sprites que se recolorean con otro criterio, partiendo del original (atlas -> [(sprites, criterio)])
    texture_extra = {BOSS_ATLAS: [(BOSS_SPRITES, colormap.is_colored)]} if recolor_boss else {}
    # ALERT_ATLAS y BOSS_ATLAS son el mismo atlas: se protegen juntos los sprites que correspondan
    hud_keep = [p for p, on in ((ALERT_SPRITES.pattern, keep_alerts), (BOSS_SPRITES.pattern, not recolor_boss)) if on]
    if hud_keep:
        texture_keep[ALERT_ATLAS] = re.compile("|".join(f"(?:{p})" for p in hud_keep))
    texture_keep[MARKER_ATLAS] = GOLD_MARKER_SPRITES if recolor_markers else MARKER_SPRITES
    shared = [p for p, on in (("wpn_", recolor_weapons), ("nnp_", recolor_ninpo)) if on]
    texture_only = {SHARED_ATLAS: re.compile("^(" + "|".join(shared) + ")")} if shared else {}
    title_rx = [TITLE_BUTTON_SPRITES.pattern] + ([LOGO_SPRITES.pattern] if recolor_logo else [])
    texture_only[TITLE_ATLAS] = re.compile("|".join(f"(?:{p})" for p in title_rx))
    textures = {k: v for k, v in TEXTURES.items()
                if (k != SHARED_ATLAS or shared) and not (keep_intro and k in INTRO_TEXTURES)
                and (k != LOGO_TEXTURE or recolor_logo) and (k not in PARTICLE_TEXTURES or recolor_particles)
                and (k not in PHOTO_TEXTURES or recolor_photos) and (k not in ITEM_TEXTURES or recolor_items)
                and (k not in ART_TEXTURES or recolor_art)}
    log(t("Color objetivo: {color}  | alertas originales: {alerts}  | intro original: {intro}  | logo: {logo}  "
          "| partículas: {particles}  | armas: {weapons}  | ninpo: {ninpo}  | marcadores: {markers}  "
          "| fotos: {photos}  | ítems: {items}  | arte: {art}  | daño: {damage}",
          color=colormap.to_hex(target), alerts=keep_alerts, intro=keep_intro, logo=recolor_logo,
          particles=recolor_particles, weapons=recolor_weapons, ninpo=recolor_ninpo,
          markers=recolor_markers, photos=recolor_photos, items=recolor_items, art=recolor_art,
          damage=recolor_damage))
    log(t("Barras de vida de jefes recoloreadas: {boss}", boss=recolor_boss))

    if recolor_art:
        log(t("El arte de los personajes está activado: este proceso puede tardar varios minutos."))

    manifest = {m["Name"]: m for m in json.load(open(man_path, encoding="utf-8-sig"))["files"]}
    orig_size = manifest[DAT]["Size"]

    # 1. dat al estado original
    if not dry_run:
        progress(0.0, t("Restaurando el archivo original..."))
        cur = os.path.getsize(dat_path)
        if cur > orig_size:
            with open(dat_path, "r+b") as f:
                f.truncate(orig_size)
        if cur < orig_size or sha256(dat_path) != manifest[DAT]["SHA256"]:
            log(t("El .dat no coincide con el original: copiando desde la copia de seguridad..."))
            shutil.copyfile(os.path.join(orig, DAT), dat_path)

    # indice: base de Assets + patch0 original de la copia
    entries = {}
    for name in sorted(os.listdir(assets)):
        if name.endswith(".csv") and name.startswith("@image"):
            entries.update(parse_csv(os.path.join(assets, name), name[:-4] + ".dat")[1])
    p1_path = os.path.join(assets, "@patch_image1.csv")
    p1 = parse_csv(p1_path, "@patch_image1.dat")[1] if os.path.isfile(p1_path) else {}
    header, p0 = parse_csv(os.path.join(orig, CSV), DAT)
    entries.update(p0)

    def arc_of(e):
        return os.path.join(orig if e["arc"] == DAT else assets, e["arc"])

    layouts = [e for e in entries.values() if any(f[0] == "layout.bin" for f in e["files"])]
    clash = [e for e in layouts if e["path"] in p1]
    if clash:
        log(t("ADVERTENCIA: {n} layouts están en @patch_image1 y se omiten.", n=len(clash)))
        layouts = [e for e in layouts if e["path"] not in p1]

    stats, cstats, kstats = collections.Counter(), collections.Counter(), collections.Counter()
    new_rows, appended, changed_layouts = {}, bytearray(), 0

    def put(data):
        nonlocal appended
        off = orig_size + len(appended)
        appended += data
        appended += PAD * (-len(appended) % ALIGN)
        return off

    # 2. layouts (colores fijos + animaciones)
    for li, e in enumerate(sorted(layouts, key=lambda e: e["path"])):
        if li % 10 == 0:
            progress(0.05 + 0.45 * li / len(layouts), t("Layouts {i}/{n}", i=li, n=len(layouts)))
        buf = bytearray(texlib.read_entry_blob(e, arc_of(e)))
        lf = next(f for f in e["files"] if f[0] == "layout.bin")
        lname = NAME_RE.search(buf, lf[2], lf[2] + lf[3])
        lname = lname.group(1).decode() if lname else ""
        if lname in keep_layouts:
            kstats["layout:" + lname] += 1
            continue
        n = 0
        lmapper = (boss_mapper if lname in BOSS_LAYOUTS
                   else player_mapper if lname == PLAYER_LAYOUT else mapper)
        for name, soff, hoff, size, csize in e["files"]:
            if name == "layout.bin":
                # particulas de la intro (plumas, ruido del logo) siguen la opcion de la intro
                parts = recolor_particles and not (keep_intro and lname in INTRO_CURVE_LAYOUTS)
                n += recolor(buf, hoff, hoff + size, lmapper, stats, keep_sprites, kstats, parts)
            elif name.startswith("curves_") and lname not in keep_curves:
                sub = bytearray(buf[hoff:hoff + size])
                before = cstats["claves"]
                try:
                    curves.recolor(sub, lmapper, cstats)
                except Exception:                  # curva con otro formato: se deja intacta
                    continue
                if cstats["claves"] != before:
                    buf[hoff:hoff + size] = sub
                    n += cstats["claves"] - before
        if not n:
            continue
        changed_layouts += 1
        comp = gdef.compress(bytes(buf), 0)
        if gdef.decompress(comp, len(buf)) != bytes(buf):
            raise ModError(t("Falló la verificación de compresión en {path}", path=e["path"]))
        line = list(e["line"])
        line[1], line[4] = str(put(comp)), str(len(comp))
        new_rows[e["path"]] = line

    log(t("Layouts modificados: {changed}/{total}  colores fijos: {colors}  animaciones: {anim}",
          changed=changed_layouts, total=len(layouts), colors=sum(stats.values()),
          anim=t("{keys} claves en {tracks} grupos RGB", keys=cstats["claves"], tracks=cstats["ternas"])))
    log(t("Conservados (según las opciones): {n}", n=sum(kstats.values())))

    by_guid = {e["path"].split("/")[-2][:8]: e for e in entries.values()}

    # 2b. datos de texto
    data_done = collections.Counter()
    for pre, (kind, desc) in TEXT_DATA.items():
        e = by_guid.get(pre)
        if e is None or e["path"] in p1:
            log(t("ADVERTENCIA: no se encontró el dato de texto {pre} ({desc}); se omite.", pre=pre, desc=t(desc)))
            continue
        buf = bytearray(texlib.read_entry_blob(e, arc_of(e)))
        f = next(x for x in e["files"] if x[0] == "Data.bin")
        n = (recolor_text_tags if kind == "tags" else recolor_text_styles)(buf, f[2], f[2] + f[3], mapper)
        if not n:
            continue
        comp = gdef.compress(bytes(buf), 0)
        if gdef.decompress(comp, len(buf)) != bytes(buf):
            raise ModError(t("Falló la verificación de compresión en {path}", path=e["path"]))
        line = list(e["line"])
        line[1], line[4] = str(put(comp)), str(len(comp))
        new_rows[e["path"]] = line
        data_done[pre] = n
    log(t("Datos de texto modificados: {n} colores en {assets} assets (etiquetas de color y estilos)",
          n=sum(data_done.values()), assets=len(data_done)))

    # 3. texturas
    rules = NAMED_TEXTURES + (((ART_NAME_RE, ART_DESC),) if recolor_art else ())
    for pre, desc in named_textures(entries, by_guid, arc_of, rules).items():
        textures.setdefault(pre, desc)
    tex_done = []
    for ti, (pre, desc) in enumerate(textures.items()):
        progress(0.5 + 0.45 * ti / len(textures), t("Textura {i}/{n}: {desc}", i=ti + 1, n=len(textures), desc=t(desc)))
        e = by_guid.get(pre)
        if e is None:
            log(t("ADVERTENCIA: no se encontró la textura {pre} ({desc}); se omite.", pre=pre, desc=t(desc)))
            continue
        if e["path"] in p1:
            log(t("ADVERTENCIA: la textura {pre} está en @patch_image1; se omite.", pre=pre))
            continue
        arc_path = arc_of(e)
        tx = texlib.load(e, arc_path)
        if tx["fmt"] not in bc.RECOLOR:
            log(t("ADVERTENCIA: formato {fmt} no soportado en {pre}; se omite.", fmt=tx["fmt"], pre=pre))
            continue
        st = collections.Counter()
        fn = bc.RECOLOR[tx["fmt"]]
        line = list(e["line"])
        files = [list(f) for f in e["files"]]
        if "".join(f"{n}/{a}/{b}/{c}/{d}/" for n, a, b, c, d in files) != line[7]:
            log(t("ADVERTENCIA: formato de índice inesperado en {pre}; se omite.", pre=pre))
            continue
        sel_re = texture_keep.get(pre) or texture_only.get(pre)
        extra = texture_extra.get(pre, [])
        if tx["kind"] == "inline":
            raw = bytearray(tx["raw"])
            f = next(f for f in files if f[0] in ("Image0.img", "Image.img"))
            region = bytearray(raw[f[2] + tx["hdr_len"]:f[2] + f[3]])
            spans_sel, spans_extra = [], []
            if sel_re or extra:
                meta_f = next(f for f in files if f[0] == "Metadata.bin")
                rects = texlib.sprite_rects(raw[meta_f[2]:meta_f[2] + meta_f[3]])
                sel = [r for k, r in rects.items() if sel_re and sel_re.match(k)]
                spans = texlib.mip_spans(tx["fmt"], tx["w"], tx["h"], tx["mips"])
                last = spans[-1]
                if last[0] + last[1] * last[2] * texlib.BLOCK[tx["fmt"]] != len(region):
                    log(t("ADVERTENCIA: estructura de mips inesperada en {pre}; se omite.", pre=pre))
                    continue
                spans_sel = texlib.sprite_blocks(tx["fmt"], tx["w"], tx["h"], tx["mips"], sel)
                st["sprites_sel"] = len(sel)
                for rx, test in extra:
                    rs = [r for k, r in rects.items() if rx.match(k)]
                    spans_extra.append((texlib.sprite_blocks(tx["fmt"], tx["w"], tx["h"], tx["mips"], rs), test))
            original = bytes(region)
            fn(region, st)
            for spans_x, test in spans_extra:  # p. ej. el dorado de los marcadores o la barra de jefes
                bc.set_target(target, test)
                for o, l in spans_x:
                    part = bytearray(original[o:o + l])
                    fn(part, st)
                    region[o:o + l] = part
                bc.set_target(target)
            if pre in texture_keep:            # los sprites protegidos conservan el original
                for o, l in spans_sel:
                    region[o:o + l] = original[o:o + l]
            elif pre in texture_only:          # solo cambian los sprites seleccionados
                recolored = bytes(region)
                region[:] = original
                for o, l in spans_sel:
                    region[o:o + l] = recolored[o:o + l]
            raw[f[2] + tx["hdr_len"]:f[2] + f[3]] = region
            comp = gdef.compress(bytes(raw), 0)
            if gdef.decompress(comp, len(raw)) != bytes(raw):
                raise ModError(t("Falló la verificación de compresión en la textura {pre}", pre=pre))
            line[1], line[4] = str(put(comp)), str(len(comp))
        else:
            if sel_re:
                log(t("ADVERTENCIA: selección de sprites no soportada en texturas streamed ({pre}); se omite.", pre=pre))
                continue
            # cabecera intacta (copiada tal cual) + cada mip recoloreado por separado
            mips = []
            for f in files:
                if not f[0].startswith("mip"):
                    continue
                data = bytearray(texlib.read_stream(arc_path, f[1], f[3], f[4]))
                fn(data, st)
                mips.append((f, data))
            if not st["blocks"]:                 # sin rojo: la textura queda como esta
                continue
            with open(arc_path, "rb") as fh:
                fh.seek(e["off"]); hdr = fh.read(e["comp"] or e["raw"])
            line[1] = str(put(hdr))
            for f, data in mips:
                if f[4]:
                    blob = gdef.compress(bytes(data), 0)
                    if gdef.decompress(blob, len(data)) != bytes(data):
                        raise ModError(t("Falló la verificación de compresión en la textura {pre}", pre=pre))
                else:
                    blob = bytes(data)
                f[1], f[4] = put(blob), (len(blob) if f[4] else 0)
            line[7] = "".join(f"{n}/{a}/{b}/{c}/{d}/" for n, a, b, c, d in files)
        new_rows[e["path"]] = line
        tex_done.append(e["path"])
        extra = ""
        if st["sprites_sel"]:
            extra = t("  [sprites protegidos: {n}]" if pre in texture_keep else "  [sprites recoloreados: {n}]",
                      n=st["sprites_sel"])
        log(t("  textura {pre} {fmt} {w}x{h} {kind} bloques={blocks}  {desc}{extra}", pre=pre, fmt=f"{tx['fmt']:4}",
              w=tx["w"], h=tx["h"], kind=f"{tx['kind']:8}", blocks=f"{st['blocks']:7}", desc=t(desc), extra=extra))

    summary = dict(layouts=changed_layouts, textures=len(tex_done), colors=sum(stats.values()),
                   curve_keys=cstats["claves"], appended=len(appended), target=colormap.to_hex(target))
    log(t("Bytes agregados al .dat: {n}  (nuevas entradas csv: {new}, redirigidas: {moved})", n=f"{len(appended):,}",
          new=sum(p not in p0 for p in new_rows), moved=sum(p in p0 for p in new_rows)))
    if dry_run:
        log(t("Simulación: no se escribió nada."))
        progress(1.0, t("Simulación terminada"))
        return summary

    # 4. append al dat
    progress(0.95, t("Escribiendo archivos..."))
    with open(dat_path, "ab") as f:
        f.write(appended)
    # 5. csv (ordenado, CRLF)
    rows = {p: e["line"] for p, e in p0.items()}
    rows.update(new_rows)
    tmp = csv_path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(header + "\r\n")
        for p in sorted(rows):
            f.write(",".join(rows[p]) + "\r\n")
    os.replace(tmp, csv_path)

    # verificacion: cada asset se relee desde los archivos finales
    progress(0.97, t("Verificando..."))
    _, final = parse_csv(csv_path, DAT)
    tex_set = set(tex_done)
    for p in new_rows:
        e = final[p]
        if p in tex_set:
            tx = texlib.load(e, dat_path)          # lee cabecera + todos los mips desde el .dat final
            if len(tx["dds"]) <= tx["hdr_len"]:
                raise ModError(t("Textura vacía tras escribir: {path}", path=p))
        else:
            texlib.read_entry_blob(e, dat_path)
    log(t("OK: {layouts} layouts y {textures} texturas verificados desde {dat}.", layouts=len(new_rows) - len(tex_set), textures=len(tex_set), dat=DAT))
    progress(1.0, t("Listo"))
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cambia el color rojo de la UI de Ninja Gaiden 4.")
    ap.add_argument("--color", default="FFFFFF", help="color objetivo RRGGBB (por defecto FFFFFF)")
    ap.add_argument("--game", help="carpeta del juego (por defecto se busca en las bibliotecas de Steam)")
    ap.add_argument("--backup", default=DEFAULT_BACKUP)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--recolor-alerts", "--no-keep-alerts", dest="recolor_alerts", action="store_true",
                    help="recolorear tambien las alertas de gameplay")
    ap.add_argument("--no-intro", action="store_true", help="intro, cinematicas de inicio y logo con color original")
    ap.add_argument("--no-particles", action="store_true", help="no recolorear las particulas de la UI")
    ap.add_argument("--no-icons", action="store_true", help="no recolorear iconos de armas y de ninpo")
    ap.add_argument("--no-markers", action="store_true", help="no recolorear los marcadores de fijado de enemigos")
    ap.add_argument("--no-photos", action="store_true", help="no recolorear fotos de NPC ni miniaturas de enemigos")
    ap.add_argument("--items", action="store_true", help="recolorear tambien los items y accesorios")
    ap.add_argument("--art", action="store_true", help="recolorear tambien el arte de los personajes (tarda varios minutos)")
    ap.add_argument("--boss", action="store_true", help="recolorear tambien las barras de vida de los jefes")
    ap.add_argument("--damage", action="store_true", help="recolorear tambien el daño y la viñeta de poca vida del jugador")
    a = ap.parse_args(argv)
    if not a.game:
        import state
        a.game = state.find_game_dir()
        if not a.game:
            print("ERROR: no se encontro el juego; usa --game", file=sys.stderr)
            return 1
    try:
        apply(a.game, colormap.parse_hex(a.color), keep_alerts=not a.recolor_alerts,
              keep_intro=a.no_intro, recolor_logo=not a.no_intro, recolor_particles=not a.no_particles,
              recolor_weapons=not a.no_icons, recolor_ninpo=not a.no_icons, recolor_markers=not a.no_markers,
              recolor_photos=not a.no_photos, recolor_items=a.items, recolor_art=a.art, recolor_damage=a.damage, recolor_boss=a.boss, dry_run=a.dry_run,
              backup_dir=a.backup)
    except (ModError, ValueError) as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
