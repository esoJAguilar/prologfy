

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
import pygame
from pyswip import Prolog

# Usa rutas relativas al proyecto, aunque se inicie desde otra carpeta.
BASE = Path(__file__).resolve().parent

prolog = Prolog()
prolog.consult((BASE / "main.pl").resolve().as_posix())

pygame.mixer.init()

canciones, indice, estado_audio = [], 0, "detenido"

def esc(texto):
    return "'" + str(texto).replace("\\", "\\\\").replace("'", "\\'") + "'"

# Convierte las respuestas de Prolog a valores fáciles de usar en Python.
def consultar(query):
    return [
        {k: (v.decode() if isinstance(v, bytes) else v) for k, v in f.items()}
        for f in prolog.query(query)
    ]

def detener_audio():
    global estado_audio
    pygame.mixer.music.stop()
    estado_audio = "detenido"
    btn_play.config(text="▶")

def cargar_lista(*_):
    global canciones, indice
    q = f"buscar_cancion({esc(var_busq.get().strip())}, T, A, Al, An, D), formato_tiempo(D, Min, Seg)"
    if var_likes.get():
        q = "le_gusta(T), " + q
    canciones, indice = consultar(q), 0
    detener_audio()
    mostrar_cancion()

# Actualiza los datos y la portada de la selección actual.
def mostrar_cancion():
    res = consultar("resumen_likes(C, S), formato_tiempo(S, M, R)")[0]
    lbl_likes.config(text=f"♥ {res['C']} ({res['M']}:{res['R']:02d})")

    
    if not canciones:
        lbl_foto.config(image="", text="Sin resultados")
        lbl_info.config(text="No se encontraron canciones")
        lbl_pos.config(text="0 / 0")
        btn_like.config(text="♡", fg="white")
        return

    
    
    c = canciones[indice]
    lbl_pos.config(text=f"{indice + 1} / {len(canciones)}")
    lbl_info.config(text=f"{c['T']}\n{c['A']} · {c['Al']} ({c['An']}) · {c['Min']}:{c['Seg']:02d}")

    
    es_like = bool(consultar(f"le_gusta({esc(c['T'])})"))
    btn_like.config(text="♥" if es_like else "♡", fg="#1DB954" if es_like else "white")

    
    
    ruta = BASE / consultar(f"archivo_portada({esc(c['T'])}, R)")[0]["R"]
    if ruta.exists():
        
        
        
        with Image.open(ruta) as img:
            foto = ImageTk.PhotoImage(img.resize((250, 250)))
        lbl_foto.config(image=foto, text="")
        lbl_foto.image = foto
    else:
        
        lbl_foto.config(image="", text="♪")

def mover(paso):
    global indice
    if not canciones:
        return
    indice = (indice + paso) % len(canciones)
    detener_audio()
    mostrar_cancion()

def play_pausa():
    global estado_audio
    if not canciones:
        return

    if estado_audio == "sonando":
        pygame.mixer.music.pause()
        estado_audio = "pausado"
        btn_play.config(text="▶")
    elif estado_audio == "pausado":
        pygame.mixer.music.unpause()
        estado_audio = "sonando"
        btn_play.config(text="⏸")
    else:
        ruta = BASE / consultar(f"archivo_audio({esc(canciones[indice]['T'])}, R)")[0]["R"]
        if ruta.exists():
            pygame.mixer.music.load(str(ruta))
            pygame.mixer.music.play()
            estado_audio = "sonando"
            btn_play.config(text="⏸")

def toggle_like():
    if not canciones:
        return
    consultar(f"toggle_like({esc(canciones[indice]['T'])}, _)")
    cargar_lista() if var_likes.get() else mostrar_cancion()

root = tk.Tk()
root.title("PrologFy")
root.geometry("390x500")
root.configure(bg="#121212")

var_busq, var_likes = tk.StringVar(), tk.BooleanVar()

tk.Entry(root, textvariable=var_busq, bg="#222", fg="white", insertbackground="white", font=("Segoe UI", 10)).pack(fill="x", padx=20, pady=(16, 6), ipady=4)
var_busq.trace_add("write", cargar_lista)

fila = tk.Frame(root, bg="#121212")
fila.pack(fill="x", padx=20)

tk.Checkbutton(fila, text="Solo Me gusta", variable=var_likes, command=cargar_lista, bg="#121212", fg="white", selectcolor="#222", activebackground="#121212").pack(side="left")

lbl_likes = tk.Label(fila, bg="#121212", fg="#1DB954", font=("Segoe UI", 9, "bold"))
lbl_likes.pack(side="right")

marco_foto = tk.Frame(root, width=250, height=250, bg="#1E1E1E")
marco_foto.pack(pady=14)
marco_foto.pack_propagate(False)

lbl_foto = tk.Label(marco_foto, bg="#1E1E1E", fg="gray")
lbl_foto.pack(fill="both", expand=True)

lbl_info = tk.Label(root, bg="#121212", fg="white", font=("Segoe UI", 10), justify="center", wraplength=340)
lbl_info.pack(pady=4)

lbl_pos = tk.Label(root, bg="#121212", fg="#999", font=("Segoe UI", 9))
lbl_pos.pack()

btns = tk.Frame(root, bg="#121212")
btns.pack(pady=12)

est = dict(bg="#222", fg="white", relief="flat", font=("Segoe UI", 13), width=3, cursor="hand2")

tk.Button(btns, text="⏮", command=lambda: mover(-1), **est).pack(side="left", padx=6)

btn_play = tk.Button(btns, text="▶", command=play_pausa, bg="#1DB954", fg="black", relief="flat", font=("Segoe UI", 13, "bold"), width=3, cursor="hand2")
btn_play.pack(side="left", padx=6)

tk.Button(btns, text="⏭", command=lambda: mover(1), **est).pack(side="left", padx=6)

btn_like = tk.Button(btns, text="♡", command=toggle_like, **est)
btn_like.pack(side="left", padx=6)

cargar_lista()

root.protocol("WM_DELETE_WINDOW", lambda: (pygame.mixer.quit(), root.destroy()))

root.mainloop()