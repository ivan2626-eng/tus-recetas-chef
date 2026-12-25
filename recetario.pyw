"""Tus Recetas Chef: busca, guarda y edita recetas del mundo. Solo usa Python estándar."""

import html
import json
import os
import re
import sys
import threading
import tkinter as tk
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk

DATOS = Path.home() / "recetario.json"
API_MEALDB = "https://www.themealdb.com/api/json/v1/1/search.php?s="
API_ELPERIODICO = "https://recetas.elperiodico.com/busqueda/q/"
NAVEGADOR = {"User-Agent": "Mozilla/5.0 (compatible; TusRecetasChef/1.0)"}
# Dirección de donación Electrum (Bitcoin). Cámbiala por la tuya cuando quieras.
DIRECCION_DONACION = "bitcoin:bc1qtu-donacion-reemplazar-con-tu-direccion-electrum"

TEMAS = {
    False: {"fondo": "#f6f7f2", "caja": "#ffffff", "texto": "#1f2a1f", "acento": "#2f6b45", "sobre": "#ffffff", "suave": "#5b6b5f"},
    True: {"fondo": "#17201b", "caja": "#212d26", "texto": "#e8eee6", "acento": "#8fcf9f", "sobre": "#10180f", "suave": "#aab8ae"},
}
NIVELES = {
    "es": ["Principiante", "Amateur", "Profesional", "Experto"],
    "en": ["Beginner", "Amateur", "Professional", "Expert"],
}
ES_A_EN = {
    "pollo": "chicken", "carne": "beef", "ternera": "beef", "cerdo": "pork", "cordero": "lamb",
    "pescado": "fish", "salmon": "salmon", "salmón": "salmon", "atun": "tuna", "atún": "tuna",
    "gambas": "prawn", "camaron": "shrimp", "camarón": "shrimp", "marisco": "seafood",
    "arroz": "rice", "pasta": "pasta", "fideos": "noodles", "sopa": "soup", "ensalada": "salad",
    "tarta": "cake", "pastel": "cake", "bizcocho": "cake", "galleta": "cookie", "galletas": "cookies",
    "pan": "bread", "huevo": "egg", "huevos": "egg", "queso": "cheese", "patata": "potato",
    "patatas": "potato", "tomate": "tomato", "verdura": "vegetable", "verduras": "vegetable",
    "lentejas": "lentil", "garbanzos": "chickpea", "pizza": "pizza", "hamburguesa": "burger",
    "desayuno": "breakfast", "postre": "dessert", "cena": "dinner", "almuerzo": "lunch",
    "paella": "paella", "tortilla": "omelette",
}
IDIOMAS = {
    "es": {
        "nombre": "Español (castellano)",
        "titulo": "Tus Recetas Chef",
        "subtitulo": "Recetas del mundo, de la búsqueda a la realización",
        "buscar": "Buscar",
        "buscar_web": "Buscar recetas en la red",
        "buscando": "Buscando en la red...",
        "modo_claro": "Modo claro",
        "modo_oscuro": "Modo oscuro",
        "nueva": "Nueva receta",
        "guardar": "Guardar receta",
        "eliminar": "Eliminar receta",
        "idioma": "Idioma",
        "nivel": "Nivel",
        "donar": "Donar (Electrum)",
        "gracias": "Gracias por las donaciones para seguir mejorando",
        "aviso_nombre": "Escribe el nombre de la receta.",
        "aviso_reemplazar": "Ya existe «{n}». ¿Reemplazarla?",
        "aviso_eliminar": "¿Eliminar «{n}»?",
        "aviso_busqueda_vacia": "Escribe el nombre de un plato para buscar en castellano.",
        "error_leer": "No se pudo leer {ruta}. No se guardará nada para no sobrescribirlo.",
        "error_guardar": "No se pudo guardar: {e}",
        "error_conexion": "No se pudo conectar. Revisa tu conexión a internet.",
        "sin_resultados": "No se encontraron resultados en la red. Prueba con otro nombre.",
        "encontradas": "{n} recetas encontradas en la red y añadidas a tu lista.",
        "plantilla": "Nivel: {nivel}\n\nIngredientes:\n- \n\nPasos:\n1. ",
        "ingredientes": "Ingredientes",
        "pasos": "Pasos",
        "fuente": "Fuente",
        "donar_info": "Puedes apoyar el proyecto con una donación Bitcoin (Electrum).\n\nDirección:\n{direccion}\n\nTambién puedes abrir la imagen QR: donaciones_electrum_qr.png",
    },
    "en": {
        "nombre": "English",
        "titulo": "Your Chef Recipes",
        "subtitulo": "World recipes, from search to the plate",
        "buscar": "Search",
        "buscar_web": "Search recipes online",
        "buscando": "Searching the web...",
        "modo_claro": "Light mode",
        "modo_oscuro": "Dark mode",
        "nueva": "New recipe",
        "guardar": "Save recipe",
        "eliminar": "Delete recipe",
        "idioma": "Language",
        "nivel": "Level",
        "donar": "Donate (Electrum)",
        "gracias": "Thanks for your donations to keep improving",
        "aviso_nombre": "Write the recipe name.",
        "aviso_reemplazar": "“{n}” already exists. Replace it?",
        "aviso_eliminar": "Delete “{n}”?",
        "aviso_busqueda_vacia": "Type a dish name to search (Spanish or English).",
        "error_leer": "Could not read {ruta}. Nothing will be saved to avoid overwriting it.",
        "error_guardar": "Could not save: {e}",
        "error_conexion": "Could not connect. Check your internet connection.",
        "sin_resultados": "No results found on the web. Try another name.",
        "encontradas": "{n} recipes found on the web and added to your list.",
        "plantilla": "Level: {nivel}\n\nIngredients:\n- \n\nSteps:\n1. ",
        "ingredientes": "Ingredients",
        "pasos": "Steps",
        "fuente": "Source",
        "donar_info": "You can support this project with a Bitcoin (Electrum) donation.\n\nAddress:\n{direccion}\n\nYou can also open the QR image: donaciones_electrum_qr.png",
    },
}
INICIALES = {
    "Tortilla de patatas": "Nivel: Principiante\n\nIngredientes:\n- 4 patatas\n- 6 huevos\n- 1 cebolla (opcional)\n- Aceite de oliva y sal\n\nPasos:\n1. Fríe las patatas y la cebolla a fuego lento.\n2. Escurre y mezcla con los huevos batidos.\n3. Cuaja en la sartén y dale la vuelta.",
    "Pan con tomate": "Nivel: Principiante\n\nIngredientes:\n- Pan de payés\n- Tomates maduros\n- Aceite de oliva y sal\n\nPasos:\n1. Tuesta el pan.\n2. Frota el tomate.\n3. Añade aceite y sal.",
    "Gazpacho": "Nivel: Amateur\n\nIngredientes:\n- 1 kg de tomates\n- 1 pepino\n- 1 pimiento verde\n- 1 diente de ajo\n- Aceite, vinagre y sal\n\nPasos:\n1. Tritura todo.\n2. Cuela y enfría 2 horas.",
}


def _limpiar_texto(texto):
    if not texto:
        return ""
    t = html.unescape(str(texto))
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _pasos_desde_instrucciones(instrucciones):
    if not instrucciones:
        return ""
    if isinstance(instrucciones, str):
        return _limpiar_texto(instrucciones)
    pasos = []
    if isinstance(instrucciones, list):
        for item in instrucciones:
            if isinstance(item, str):
                txt = _limpiar_texto(item)
            elif isinstance(item, dict):
                if "itemListElement" in item:
                    for sub in item.get("itemListElement") or []:
                        txt = _limpiar_texto((sub or {}).get("text") or (sub or {}).get("name"))
                        if txt:
                            pasos.append(txt)
                    continue
                txt = _limpiar_texto(item.get("text") or item.get("name") or "")
            else:
                txt = ""
            if txt:
                pasos.append(txt)
    if not pasos:
        return ""
    if len(pasos) == 1:
        return pasos[0]
    return "\n".join(f"{i}. {p}" for i, p in enumerate(pasos, 1))


def _receta_desde_jsonld(data):
    items = data if isinstance(data, list) else (data.get("@graph", [data]) if isinstance(data, dict) else [])
    for item in items:
        if not isinstance(item, dict):
            continue
        tipo = item.get("@type")
        tipos = tipo if isinstance(tipo, list) else [tipo]
        if "Recipe" not in tipos:
            continue
        nombre = _limpiar_texto(item.get("name"))
        ingredientes = item.get("recipeIngredient") or []
        if isinstance(ingredientes, str):
            ingredientes = [ingredientes]
        ingredientes = [_limpiar_texto(i) for i in ingredientes if _limpiar_texto(i)]
        instrucciones = _pasos_desde_instrucciones(item.get("recipeInstructions"))
        if nombre and (ingredientes or instrucciones):
            return {"nombre": nombre, "ingredientes": ingredientes, "pasos": instrucciones}
    return None


def _leer_url(url):
    req = urllib.request.Request(url, headers=NAVEGADOR)
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", errors="ignore")


def buscar_elperiodico(consulta, limite=6):
    url = API_ELPERIODICO + urllib.parse.quote(consulta.strip())
    html_doc = _leer_url(url)
    enlaces = re.findall(r'href="(https://recetas\.elperiodico\.com/[^"]*\.html)"', html_doc)
    vistos = []
    for u in enlaces:
        if "listado_receta" in u or "/busqueda/" in u:
            continue
        if u not in vistos:
            vistos.append(u)
        if len(vistos) >= limite:
            break
    recetas = []
    for u in vistos:
        try:
            doc = _leer_url(u)
            for bloque in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', doc, re.S):
                try:
                    data = json.loads(bloque.strip())
                except ValueError:
                    continue
                rec = _receta_desde_jsonld(data)
                if rec:
                    rec["fuente"] = "Recetas El Periódico"
                    rec["url"] = u
                    recetas.append(rec)
                    break
        except (OSError, ValueError):
            continue
    return recetas


def buscar_mealdb(consulta):
    req = urllib.request.Request(API_MEALDB + urllib.parse.quote(consulta), headers=NAVEGADOR)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r).get("meals") or []


class Recetario:
    def __init__(self, root):
        self.root = root
        self.recetas, self.oscuro, self.idioma, self.nivel, self.puede_guardar = dict(INICIALES), False, "es", "Principiante", True
        if DATOS.exists():
            try:
                d = json.loads(DATOS.read_text(encoding="utf-8"))
                self.recetas = d.get("recetas", self.recetas)
                self.oscuro = d.get("oscuro", False)
                self.idioma = d.get("idioma", "es")
                self.nivel = d.get("nivel", "Principiante")
                if self.idioma not in IDIOMAS:
                    self.idioma = "es"
            except (OSError, ValueError, KeyError):
                self.puede_guardar = False
                messagebox.showerror("Recetario", self.t("error_leer").format(ruta=DATOS))

        root.geometry("1040x640")
        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")

        cabecera = ttk.Frame(root, padding=(12, 12, 12, 4))
        cabecera.pack(fill="x")
        self.etq_titulo = ttk.Label(cabecera, font=("Georgia", 20, "bold"))
        self.etq_titulo.pack(anchor="w")
        self.etq_sub = ttk.Label(cabecera)
        self.etq_sub.pack(anchor="w")

        barra = ttk.Frame(root, padding=(12, 6, 12, 10))
        barra.pack(fill="x")
        self.etq_buscar = ttk.Label(barra)
        self.etq_buscar.pack(side="left")
        self.busqueda = tk.StringVar()
        self.busqueda.trace_add("write", lambda *_: self.listar())
        ttk.Entry(barra, textvariable=self.busqueda, width=26).pack(side="left", padx=8)
        self.boton_web = ttk.Button(barra, command=self.buscar_web)
        self.boton_web.pack(side="left")

        self.boton_tema = ttk.Button(barra, command=self.cambiar_tema)
        self.boton_tema.pack(side="right")
        self.selector_idioma = ttk.Combobox(barra, state="readonly", width=18, values=[IDIOMAS[k]["nombre"] for k in ("es", "en")])
        self.selector_idioma.pack(side="right", padx=(0, 8))
        self.selector_idioma.bind("<<ComboboxSelected>>", self.cambiar_idioma)
        self.etq_idioma = ttk.Label(barra)
        self.etq_idioma.pack(side="right", padx=(0, 6))
        self.etq_nivel = ttk.Label(barra)
        self.etq_nivel.pack(side="right", padx=(0, 6))
        self.selector_nivel = ttk.Combobox(barra, state="readonly", width=12)
        self.selector_nivel.pack(side="right", padx=(0, 8))
        self.selector_nivel.bind("<<ComboboxSelected>>", self.cambiar_nivel)

        cuerpo = ttk.Frame(root, padding=(12, 0, 12, 8))
        cuerpo.pack(fill="both", expand=True)
        self.lista = tk.Listbox(cuerpo, width=32, font=("Segoe UI", 11), borderwidth=0, highlightthickness=0, exportselection=False)
        self.lista.pack(side="left", fill="y")
        self.lista.bind("<<ListboxSelect>>", self.abrir)

        ficha = ttk.Frame(cuerpo)
        ficha.pack(side="left", fill="both", expand=True, padx=(12, 0))
        self.nombre = tk.StringVar()
        self.campo = ttk.Entry(ficha, textvariable=self.nombre, font=("Georgia", 16))
        self.campo.pack(fill="x")
        botones = ttk.Frame(ficha)
        botones.pack(side="bottom", fill="x")
        self.botones_accion = []
        for accion in (self.nueva, self.guardar, self.eliminar):
            b = ttk.Button(botones, command=accion)
            b.pack(side="left", padx=(0, 8))
            self.botones_accion.append(b)
        self.texto = tk.Text(ficha, wrap="word", font=("Segoe UI", 11), borderwidth=0, padx=12, pady=12, undo=True, height=1)
        self.texto.pack(fill="both", expand=True, pady=8)

        pie = ttk.Frame(root, padding=(12, 0, 12, 12))
        pie.pack(fill="x")
        self.etq_gracias = ttk.Label(pie)
        self.etq_gracias.pack(side="left")
        self.boton_donar = ttk.Button(pie, command=self.mostrar_donacion)
        self.boton_donar.pack(side="right")

        self.actual = None
        self._buscando = False
        self.aplicar_idioma()
        self.pintar()
        self.listar()

    def t(self, clave):
        return IDIOMAS.get(self.idioma, IDIOMAS["es"]).get(clave, clave)

    def aplicar_idioma(self):
        self.root.title(self.t("titulo"))
        self.etq_titulo.configure(text=self.t("titulo"))
        self.etq_sub.configure(text=self.t("subtitulo"))
        self.etq_buscar.configure(text=self.t("buscar"))
        self.boton_web.configure(text=self.t("buscando") if self._buscando else self.t("buscar_web"))
        self.etq_idioma.configure(text=self.t("idioma"))
        self.etq_nivel.configure(text=self.t("nivel"))
        self.boton_tema.configure(text=self.t("modo_claro") if self.oscuro else self.t("modo_oscuro"))
        self.etq_gracias.configure(text=self.t("gracias"))
        self.boton_donar.configure(text=self.t("donar"))
        textos = [self.t("nueva"), self.t("guardar"), self.t("eliminar")]
        for b, txt in zip(self.botones_accion, textos):
            b.configure(text=txt)
        nombres = list(IDIOMAS.keys())
        self.selector_idioma.current(nombres.index(self.idioma) if self.idioma in nombres else 0)
        niveles = NIVELES[self.idioma]
        self.selector_nivel["values"] = niveles
        # mantener nivel seleccionado si existe en este idioma, si no usar el primero
        if self.nivel not in niveles:
            # intentar mapear por índice
            otros = NIVELES["es"] if self.idioma == "en" else NIVELES["en"]
            if self.nivel in otros:
                self.nivel = niveles[otros.index(self.nivel)]
            else:
                self.nivel = niveles[0]
        self.selector_nivel.set(self.nivel)

    def cambiar_idioma(self, _=None):
        valor = self.selector_idioma.get()
        anterior = self.idioma
        for k, v in IDIOMAS.items():
            if v["nombre"] == valor:
                self.idioma = k
                break
        # mapear nivel entre idiomas
        if anterior != self.idioma:
            niveles_ant = NIVELES[anterior]
            niveles_nue = NIVELES[self.idioma]
            if self.nivel in niveles_ant:
                self.nivel = niveles_nue[niveles_ant.index(self.nivel)]
        self.aplicar_idioma()
        self.escribir()

    def cambiar_nivel(self, _=None):
        self.nivel = self.selector_nivel.get()
        self.escribir()

    def pintar(self):
        c = TEMAS[self.oscuro]
        self.root.configure(bg=c["fondo"])
        for estilo in (".", "TFrame", "TLabel"):
            self.estilo.configure(estilo, background=c["fondo"], foreground=c["texto"])
        self.estilo.configure("TLabel", font=("Segoe UI", 10))
        self.estilo.configure("TButton", background=c["acento"], foreground=c["sobre"], borderwidth=0, padding=7)
        self.estilo.map("TButton", background=[("active", c["texto"])], foreground=[("active", c["fondo"])])
        self.estilo.configure("TEntry", fieldbackground=c["caja"], foreground=c["texto"], insertcolor=c["texto"])
        self.estilo.configure("TCombobox", fieldbackground=c["caja"], foreground=c["texto"])
        self.estilo.map("TCombobox", fieldbackground=[("readonly", c["caja"])], foreground=[("readonly", c["texto"])])
        for w in (self.lista, self.texto):
            w.configure(bg=c["caja"], fg=c["texto"], selectbackground=c["acento"], selectforeground=c["sobre"])
        self.texto.configure(insertbackground=c["texto"])
        self.etq_titulo.configure(font=("Georgia", 20, "bold"))
        self.etq_sub.configure(foreground=c["suave"])
        self.etq_gracias.configure(foreground=c["suave"])
        self.boton_tema.configure(text=self.t("modo_claro") if self.oscuro else self.t("modo_oscuro"))

    def cambiar_tema(self):
        self.oscuro = not self.oscuro
        self.pintar()
        self.escribir()

    def escribir(self):
        if self.puede_guardar:
            try:
                DATOS.write_text(
                    json.dumps({"recetas": self.recetas, "oscuro": self.oscuro, "idioma": self.idioma, "nivel": self.nivel}, ensure_ascii=False),
                    encoding="utf-8",
                )
            except OSError as e:
                messagebox.showerror(self.t("titulo"), self.t("error_guardar").format(e=e))

    def listar(self):
        q = self.busqueda.get().lower()
        self.lista.delete(0, "end")
        for n in sorted(self.recetas, key=str.lower):
            if q in n.lower() or q in self.recetas[n].lower():
                self.lista.insert("end", n)

    def mostrar(self, nombre, texto):
        self.actual = nombre or None
        self.nombre.set(nombre)
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", texto)

    def abrir(self, _):
        sel = self.lista.curselection()
        if sel:
            n = self.lista.get(sel[0])
            self.mostrar(n, self.recetas[n])

    def nueva(self):
        self.mostrar("", self.t("plantilla").format(nivel=self.nivel))
        self.campo.focus_set()

    def guardar(self):
        n = self.nombre.get().strip()
        if not n:
            messagebox.showinfo(self.t("titulo"), self.t("aviso_nombre"))
            return
        if n != self.actual and n in self.recetas and not messagebox.askyesno(self.t("titulo"), self.t("aviso_reemplazar").format(n=n)):
            return
        if self.actual and n != self.actual:
            self.recetas.pop(self.actual, None)
        self.recetas[n] = self.texto.get("1.0", "end").strip()
        self.actual = n
        self.escribir()
        self.listar()

    def eliminar(self):
        if self.actual in self.recetas and messagebox.askyesno(self.t("titulo"), self.t("aviso_eliminar").format(n=self.actual)):
            del self.recetas[self.actual]
            self.mostrar("", "")
            self.escribir()
            self.listar()

    def mostrar_donacion(self):
        # intentar abrir el QR si existe junto a la app
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        qr = base / "donaciones_electrum_qr.png"
        msg = self.t("donar_info").format(direccion=DIRECCION_DONACION)
        if qr.exists():
            try:
                os.startfile(str(qr))  # Windows
            except OSError:
                try:
                    webbrowser.open(qr.as_uri())
                except Exception:
                    pass
        messagebox.showinfo(self.t("donar"), msg)

    def _texto_receta_es(self, rec):
        ing = "\n".join(f"- {i}" for i in rec.get("ingredientes") or [])
        pasos = rec.get("pasos") or ""
        cab = f"{self.t('nivel')}: {self.nivel}\n\n" if self.nivel else ""
        texto = f"{cab}{self.t('ingredientes')}:\n{ing}\n\n{self.t('pasos')}:\n{pasos}"
        fuente = rec.get("fuente")
        url = rec.get("url")
        if fuente or url:
            texto += f"\n\n{self.t('fuente')}: {fuente or ''}"
            if url:
                texto += f"\n{url}"
        return texto.strip()

    def _texto_receta_mealdb(self, m):
        instrucciones = (m.get("strInstructions") or "").strip()
        if self.idioma == "es":
            instrucciones = (m.get("strInstructionsES") or "").strip() or instrucciones
        ing = [f"- {(m.get(f'strMeasure{i}') or '').strip()} {m[f'strIngredient{i}'].strip()}"
               for i in range(1, 21) if (m.get(f"strIngredient{i}") or "").strip()]
        cab = f"{self.t('nivel')}: {self.nivel}\n\n"
        return f"{cab}{self.t('ingredientes')}:\n" + "\n".join(ing) + f"\n\n{self.t('pasos')}:\n" + instrucciones

    def buscar_web(self):
        q = self.busqueda.get().strip()
        if not q:
            messagebox.showinfo(self.t("titulo"), self.t("aviso_busqueda_vacia"))
            return
        self._buscando = True
        self.boton_web.configure(state="disabled", text=self.t("buscando"))
        resultado = []

        def descargar():
            encontradas = []
            errores = 0
            try:
                encontradas.extend(buscar_elperiodico(q, limite=6))
            except (OSError, ValueError):
                errores += 1
            if len(encontradas) < 3:
                try:
                    comidas = buscar_mealdb(q)
                    if not comidas and self.idioma == "es":
                        clave = q.lower().strip()
                        alternativa = ES_A_EN.get(clave)
                        if not alternativa:
                            palabras = [ES_A_EN.get(p.lower(), p) for p in q.split()]
                            candidata = " ".join(palabras)
                            if candidata.lower() != clave:
                                alternativa = candidata
                        if alternativa:
                            comidas = buscar_mealdb(alternativa)
                    for m in comidas:
                        nombre = (m.get("strMeal") or "Receta").strip()
                        encontradas.append({"nombre": nombre, "texto": self._texto_receta_mealdb(m), "fuente": "TheMealDB"})
                except (OSError, ValueError):
                    errores += 1
            if not encontradas and errores >= 2:
                resultado.append(None)
            else:
                resultado.append(encontradas)

        def revisar():
            if not resultado:
                self.root.after(200, revisar)
                return
            self._buscando = False
            self.boton_web.configure(state="normal", text=self.t("buscar_web"))
            comidas = resultado[0]
            if comidas is None:
                messagebox.showerror(self.t("titulo"), self.t("error_conexion"))
                return
            if not comidas:
                messagebox.showinfo(self.t("titulo"), self.t("sin_resultados"))
                return
            anadidas = 0
            for rec in comidas:
                nombre = (rec.get("nombre") or "Receta").strip()
                if not nombre:
                    continue
                texto = rec.get("texto") or self._texto_receta_es(rec)
                if nombre not in self.recetas:
                    self.recetas[nombre] = texto
                    anadidas += 1
                else:
                    alt = f"{nombre} ({rec.get('fuente', 'web')})"
                    if alt not in self.recetas:
                        self.recetas[alt] = texto
                        anadidas += 1
            self.escribir()
            self.listar()
            messagebox.showinfo(self.t("titulo"), self.t("encontradas").format(n=anadidas if anadidas else len(comidas)))

        threading.Thread(target=descargar, daemon=True).start()
        revisar()


if __name__ == "__main__":
    ventana = tk.Tk()
    Recetario(ventana)
    ventana.mainloop()
