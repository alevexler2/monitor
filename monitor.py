import tkinter as tk
from tkinter import ttk
import psutil
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# --- Variables globales para datos históricos ---
cpu_data = []
ram_data = []
MAX_POINTS = 50  # Número de puntos visibles en gráficos

# --- Función para actualizar los datos ---
def actualizar_datos():
    # --- Valores ---
    cpu_total = psutil.cpu_percent(interval=0.5)
    ram_percent = psutil.virtual_memory().percent
    disco_percent = psutil.disk_usage('/').percent
    cpu_freq = psutil.cpu_freq()
    
    # Actualizar labels
    cpu_label.config(text=f"CPU: {cpu_total}%")
    ram_label.config(text=f"RAM: {ram_percent}%")
    disco_label.config(text=f"Disco: {disco_percent}%")
    if cpu_freq:
        freq_label.config(text=f"CPU Freq: {cpu_freq.current:.1f} MHz")
    else:
        freq_label.config(text="CPU Freq: N/A")
    
    # Uso por núcleo
    cores_usage = psutil.cpu_percent(interval=None, percpu=True)
    cores_text = " | ".join(f"{i+1}:{u}%" for i, u in enumerate(cores_usage))
    cores_label.config(text=f"Núcleos: {cores_text}")
    
    # Actualizar datos históricos para gráficos
    cpu_data.append(cpu_total)
    ram_data.append(ram_percent)
    if len(cpu_data) > MAX_POINTS:
        cpu_data.pop(0)
    if len(ram_data) > MAX_POINTS:
        ram_data.pop(0)
    
    # Actualizar gráficos
    line_cpu.set_data(range(len(cpu_data)), cpu_data)
    line_ram.set_data(range(len(ram_data)), ram_data)
    ax_cpu.set_xlim(0, MAX_POINTS)
    ax_ram.set_xlim(0, MAX_POINTS)
    canvas_cpu.draw()
    canvas_ram.draw()
    
    # Repetir cada segundo
    root.after(500, actualizar_datos)

# --- Ventana principal ---
root = tk.Tk()
root.title("Monitor de Sistema")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
window_width = int(screen_width * 0.8)
window_height = int(screen_height * 0.8)
root.geometry(f"{window_width}x{window_height}")
root.configure(bg="#1e1e1e")

# --- Frames 4 cuadrantes ---
frame_tl = tk.Frame(root, bg="#2e2e2e")  # CPU
frame_tr = tk.Frame(root, bg="#3e3e3e")  # RAM
frame_bl = tk.Frame(root, bg="#4e4e4e")  # Disco
frame_br = tk.Frame(root, bg="#5e5e5e")  # CPU Freq
frame_center = tk.Frame(root, bg="#6e6e6e")  # Núcleos

root.rowconfigure(0, weight=1)
root.rowconfigure(1, weight=1)
root.rowconfigure(2, weight=0)  # fila central
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)

frame_tl.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
frame_tr.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
frame_bl.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
frame_br.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
frame_center.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
root.rowconfigure(2, weight=1)

# --- Labels ---
cpu_label = ttk.Label(frame_tl, text="CPU: 0%", foreground="white", background="#2e2e2e", font=("Arial", 16, "bold"))
cpu_label.pack(expand=True)

ram_label = ttk.Label(frame_tr, text="RAM: 0%", foreground="white", background="#3e3e3e", font=("Arial", 16, "bold"))
ram_label.pack(expand=True)

disco_label = ttk.Label(frame_bl, text="Disco: 0%", foreground="white", background="#4e4e4e", font=("Arial", 16, "bold"))
disco_label.pack(expand=True)

freq_label = ttk.Label(frame_br, text="CPU Freq: N/A", foreground="white", background="#5e5e5e", font=("Arial", 16, "bold"))
freq_label.pack(expand=True)

cores_label = ttk.Label(frame_center, text="Núcleos: 0%", foreground="white", background="#6e6e6e", font=("Arial", 14, "bold"))
cores_label.pack(expand=True, fill="both")

# --- Gráficos ---
# CPU
fig_cpu, ax_cpu = plt.subplots(figsize=(4,2))
line_cpu, = ax_cpu.plot([], [], color='lime')
ax_cpu.set_ylim(0, 100)
ax_cpu.set_ylabel("CPU %")
ax_cpu.set_xlabel("Tiempo (frames)")
canvas_cpu = FigureCanvasTkAgg(fig_cpu, master=frame_tl)
canvas_cpu.get_tk_widget().pack(fill="both", expand=True)

# RAM
fig_ram, ax_ram = plt.subplots(figsize=(4,2))
line_ram, = ax_ram.plot([], [], color='orange')
ax_ram.set_ylim(0, 100)
ax_ram.set_ylabel("RAM %")
ax_ram.set_xlabel("Tiempo (frames)")
canvas_ram = FigureCanvasTkAgg(fig_ram, master=frame_tr)
canvas_ram.get_tk_widget().pack(fill="both", expand=True)

# Inicializar CPU para evitar primer valor 0%
psutil.cpu_percent(interval=None)

# Iniciar actualización
actualizar_datos()

root.mainloop()
