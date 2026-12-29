"""generate_example.py - Gestiona los ejemplos jugables de la web RCBasic (data/examples.json).
Requiere Pillow:  pip install pillow
"""
import json, os, re, shutil
from tkinter import *
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
import keywords

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- datos (sin interfaz) ----------------

def path(*parts):
    return os.path.join(BASE_DIR, *parts)

def load_items():
    try:
        with open(path("data", "examples.json"), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def write_items(items):
    """Guarda con copia de seguridad (.bak) y sin dejar el archivo a medias."""
    target = path("data", "examples.json")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        shutil.copy(target, target + ".bak")
    with open(target + ".tmp", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(target + ".tmp", target)

def slug_of(entry):
    return entry["play"].split("/")[1]

def save_example(name, image_src="", web_src="", code="", index=None):
    """Crea (index=None) o actualiza un ejemplo. Devuelve su posición."""
    name = name.strip()
    slug = re.sub(r"\W+", "_", name).strip("_")
    if not slug:
        raise ValueError("Escribe un nombre con letras o números.")
    items = load_items()
    for i, other in enumerate(items):
        if i != index and (other["name"].lower() == name.lower()
                           or (index is None and slug_of(other).lower() == slug.lower())):
            raise ValueError(f"Ya existe «{other['name']}». Selecciónalo en la lista para editarlo.")
    old = items[index] if index is not None else None
    if old:
        slug = slug_of(old)  # al renombrar, la carpeta y el enlace se mantienen
    if web_src and not find_html(web_src, os.path.basename(web_src)):
        raise ValueError("No encuentro el HTML del juego en esa carpeta.")
    image = old["image"] if old else ""
    if image_src:
        image = f"example_img/{slug}.webp"
        os.makedirs(path("example_img"), exist_ok=True)
        Image.open(image_src).save(path(image), "WEBP", quality=85)
    image = image or black_image()
    folder = path("play", slug)
    os.makedirs(folder, exist_ok=True)
    if web_src and os.path.realpath(web_src) != os.path.realpath(folder):
        shutil.copytree(web_src, folder, dirs_exist_ok=True)
    source = os.path.join(folder, "source.bas")
    if code.strip():
        with open(source, "w", encoding="utf-8") as f:
            f.write(code.rstrip() + "\n")
    elif os.path.exists(source):
        os.remove(source)
    page = find_html(folder, slug) or (old["play"].split("/")[-1] if old else f"{slug}.html")
    entry = {"name": name, "image": image, "play": f"play/{slug}/{page}"}
    if old:
        items[index] = entry
    else:
        items.append(entry)
        index = len(items) - 1
    write_items(items)
    return index

def key(text):
    """'Sprite Test', 'Sprite_Test' y 'sprite-test' cuentan como el mismo nombre."""
    return re.sub(r"[\W_]+", "", text).lower()

def find_html(folder, name):
    """El HTML con el nombre de la carpeta; si no, index.html; si no, el único que haya."""
    if not os.path.isdir(folder):
        return None
    pages = sorted(f for f in os.listdir(folder) if f.lower().endswith((".html", ".htm")))
    for page in pages:
        if key(os.path.splitext(page)[0]) == key(name):
            return page
    if "index.html" in pages:
        return "index.html"
    return pages[0] if len(pages) == 1 else None

def find_image(name):
    """Imagen con el mismo nombre: primero en la carpeta del juego, luego en example_img."""
    for where in (f"play/{name}", "example_img"):
        if os.path.isdir(path(where)):
            for f in sorted(os.listdir(path(where))):
                stem, ext = os.path.splitext(f)
                if ext.lower() in (".webp", ".png", ".jpg", ".jpeg", ".gif") and key(stem) == key(name):
                    return f"{where}/{f}"
    return ""

BLACK = "example_img/_negro.webp"

def black_image():
    """Imagen negra compartida para los ejemplos sin imagen."""
    if not os.path.isfile(path(BLACK)):
        os.makedirs(path("example_img"), exist_ok=True)
        Image.new("RGB", (640, 400), "black").save(path(BLACK), "WEBP")
    return BLACK

def autocomplete():
    """Recorre play/ y añade o actualiza las entradas. Devuelve (nuevos, actualizados, avisos)."""
    items = load_items()
    added = updated = 0
    warnings = []
    os.makedirs(path("play"), exist_ok=True)
    for folder in sorted(os.listdir(path("play"))):
        page = find_html(path("play", folder), folder)
        if not page:
            if os.path.isdir(path("play", folder)) and set(os.listdir(path("play", folder))) - {".gitkeep", "source.bas"}:
                warnings.append(f"{folder}: no encuentro su HTML")
            continue
        image = find_image(folder)
        play = f"play/{folder}/{page}"
        old = next((x for x in items if key(slug_of(x)) == key(folder)), None)
        if old:
            new = dict(old, play=play)
            missing = not os.path.isfile(path(old["image"]))
            if image and (missing or old["image"] == BLACK or image.startswith("play/")):
                new["image"] = image
            elif missing:
                new["image"] = black_image()
            if new != old:
                old.update(new)
                updated += 1
        else:
            items.append({"name": folder.replace("_", " "), "image": image or black_image(), "play": play})
            added += 1
    kept = [x for x in items if os.path.isfile(path(x["play"]))]
    removed = len(items) - len(kept)
    if removed:
        warnings.insert(0, f"Quitados por no estar en play: {removed}")
    if added or updated or removed:
        write_items(kept)
    return added, updated, warnings

# ---------------- interfaz ----------------

def word_regex(words):
    words = sorted({w.strip() for w in words if w.strip()}, key=len, reverse=True)
    return r"(?<!\w)(?:" + "|".join(map(re.escape, words)) + r")(?![\w$])"

# el orden importa: cadenas y comentarios primero, para no colorear dentro de ellos
TOKENS = re.compile("|".join([
    r'(?P<string>"[^"\n]*"?)', r"(?P<comment>'[^\n]*)",
    f"(?P<keyword>{word_regex(keywords.kw)})", f"(?P<key>{word_regex(keywords.keys)})",
    r"(?P<number>\b\d+(?:\.\d+)?\b)"]), re.IGNORECASE)
COLORS = {"string": "#e06c75", "comment": "#7f848e", "keyword": "#7aa2f7",
          "key": "#56b6c2", "number": "#d19a66"}

class App:
    def __init__(self, root):
        self.root = root
        root.title("RCBasic · Ejemplos")
        root.geometry("980x640")

        left = Frame(root, padx=8, pady=8)
        left.pack(side="left", fill="y")
        self.query = StringVar()
        self.query.trace_add("write", lambda *_: self.refresh())
        Label(left, text="Buscar").pack(anchor="w")
        Entry(left, textvariable=self.query).pack(fill="x")
        self.listbox = Listbox(left, width=30, exportselection=False)
        self.listbox.pack(fill="y", expand=True, pady=6)
        self.listbox.bind("<<ListboxSelect>>", self.select)
        for text, cmd in (("Autocompletar desde play", self.auto), ("Nuevo", self.new), ("Subir", lambda: self.move(-1)),
                          ("Bajar", lambda: self.move(1)), ("Quitar de la lista", self.delete)):
            Button(left, text=text, command=cmd).pack(fill="x", pady=1)

        right = Frame(root, padx=8, pady=8)
        right.pack(side="left", fill="both", expand=True)
        Label(right, text="Nombre").pack(anchor="w")
        self.name = Entry(right, font=("Arial", 14))
        self.name.pack(fill="x")
        row = Frame(right)
        row.pack(fill="x", pady=6)
        Button(row, text="Cargar imagen", command=self.load_img).pack(side="left")
        Button(row, text="Cargar carpeta del juego", command=self.load_assets).pack(side="left", padx=6)
        self.status = Label(right, anchor="w")
        self.status.pack(fill="x")
        self.preview = Label(right)
        self.preview.pack()
        Label(right, text="Código RCBasic (opcional)").pack(anchor="w")
        Button(right, text="Guardar (Ctrl+S)", command=self.save).pack(side="bottom", fill="x", pady=(6, 0))
        self.code = ScrolledText(right, font=("Consolas", 11), bg="#1e222a", fg="#dcdfe4",
                                 insertbackground="white", undo=True, height=10)
        self.code.pack(fill="both", expand=True)
        for tag, color in COLORS.items():
            self.code.tag_config(tag, foreground=color)
        self.code.bind("<KeyRelease>", self.highlight)
        root.bind("<Control-s>", lambda e: self.save())
        root.protocol("WM_DELETE_WINDOW", self.close)
        autocomplete()  # recoge lo que haya en play/ al abrir
        self.new(ask=False)

    # --- estado ---
    def state(self):
        return (self.name.get(), self.code.get("1.0", "end-1c"), self.img_src, self.web_src)

    def can_leave(self):
        return self.state() == self.saved or messagebox.askyesno("RCBasic", "¿Descartar los cambios sin guardar?")

    def fill(self, index):
        self.index, self.img_src, self.web_src = index, "", ""
        entry = load_items()[index] if index is not None else None
        self.name.delete(0, "end")
        self.code.delete("1.0", "end")
        self.show_image("")
        note = "Nuevo ejemplo"
        if entry:
            self.name.insert(0, entry["name"])
            self.show_image(path(entry["image"]))
            source = path("play", slug_of(entry), "source.bas")
            if os.path.exists(source):
                with open(source, encoding="utf-8", errors="replace") as f:
                    self.code.insert("1.0", f.read().rstrip("\n"))
            ready = os.path.isfile(path(entry["play"]))
            note = f"{entry['play']}  —  {'listo para jugar' if ready else 'falta el juego'}"
        self.status.config(text=note)
        self.code.edit_reset()
        self.highlight()
        self.saved = self.state()

    def refresh(self):
        text = self.query.get().lower()
        self.shown = []
        self.listbox.delete(0, "end")
        for i, entry in enumerate(load_items()):
            if text in entry["name"].lower():
                mark = "✔" if os.path.isfile(path(entry["play"])) else "○"
                self.listbox.insert("end", f"{mark}  {entry['name']}")
                self.shown.append(i)
        if getattr(self, "index", None) in self.shown:
            self.listbox.selection_set(self.shown.index(self.index))

    # --- acciones ---
    def auto(self):
        if not self.can_leave():
            return
        added, updated, warnings = autocomplete()
        self.fill(None)
        self.refresh()
        messagebox.showinfo("RCBasic", "\n".join([f"Nuevos: {added}   Actualizados: {updated}", *warnings[:15]]))

    def new(self, ask=True):
        if ask and not self.can_leave():
            return
        self.fill(None)
        self.refresh()

    def select(self, _=None):
        chosen = self.listbox.curselection()
        if not chosen or self.shown[chosen[0]] == self.index:
            return
        target = self.shown[chosen[0]]
        if self.can_leave():
            self.fill(target)
        self.refresh()

    def move(self, step):
        items = load_items()
        i = self.index
        if i is None or not 0 <= i + step < len(items):
            return
        items[i], items[i + step] = items[i + step], items[i]
        write_items(items)
        self.index = i + step
        self.refresh()

    def delete(self):
        if self.index is None:
            return
        items = load_items()
        if messagebox.askyesno("RCBasic", f"¿Quitar «{items[self.index]['name']}» de la web?\nSus archivos no se borran."):
            del items[self.index]
            write_items(items)
            self.new(ask=False)

    def show_image(self, file):
        self.photo = None
        if os.path.isfile(file):
            picture = Image.open(file).convert("RGBA")
            picture.thumbnail((260, 160))
            self.photo = ImageTk.PhotoImage(picture)
        self.preview.config(image=self.photo or "")

    def load_img(self):
        file = filedialog.askopenfilename(title="Selecciona la imagen",
                                          filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.webp")])
        if file:
            self.img_src = file
            self.show_image(file)

    def load_assets(self):
        folder = filedialog.askdirectory(title="Carpeta de la versión web")
        if not folder:
            return
        if not find_html(folder, os.path.basename(folder)):
            messagebox.showwarning("RCBasic", "No encuentro el HTML del juego en esa carpeta.")
            return
        self.web_src = folder
        self.status.config(text=f"Juego por copiar: {folder}")

    def save(self):
        name, code, img, web = self.state()
        try:
            index = save_example(name, img, web, code, self.index)
        except (OSError, ValueError) as error:
            messagebox.showerror("RCBasic", str(error))
            return
        self.query.set("")
        self.fill(index)
        self.refresh()
        self.status.config(text="Guardado. " + self.status.cget("text"))

    def highlight(self, _=None):
        for tag in COLORS:
            self.code.tag_remove(tag, "1.0", "end")
        for m in TOKENS.finditer(self.code.get("1.0", "end-1c")):
            self.code.tag_add(m.lastgroup, f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def close(self):
        if self.can_leave():
            self.root.destroy()

if __name__ == "__main__":
    root = Tk()
    App(root)
    root.mainloop()
