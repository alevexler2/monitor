import tkinter as tk
from tkinter import ttk
import psutil
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

class SystemMonitorApp:
    """
    Aplicación de monitor de sistema en tiempo real usando Tkinter y Matplotlib.

    Muestra:
    - Uso total de CPU
    - Uso de RAM
    - Uso de disco
    - Frecuencia de CPU
    - Uso por núcleo de CPU
    - Gráficos en tiempo real de CPU y RAM

    Atributos:
        MAX_POINTS (int): Número máximo de puntos históricos en los gráficos.
        root (tk.Tk): Ventana principal de Tkinter.
        cpu_data (list): Lista de valores históricos de CPU.
        ram_data (list): Lista de valores históricos de RAM.
    """

    MAX_POINTS = 50

    def __init__(self, root):
        """
        Inicializa la aplicación, configurando ventana, estilos, frames, labels y gráficos.

        Args:
            root (tk.Tk): Ventana principal de Tkinter.
        """
        self.root = root
        self.root.title("💻 Monitor de Sistema")
        self.root.geometry("1000x600")
        self.root.configure(bg="#121212")

        # Datos históricos
        self.cpu_data = []
        self.ram_data = []

        # Configurar estilos de labels
        self._setup_styles()

        # Inicializar frames, labels y gráficos
        self._setup_frames()
        self._setup_labels()
        self._setup_graphs()

        # Inicializar medición CPU para evitar primer valor 0%
        psutil.cpu_percent(interval=None)

        # Iniciar actualización periódica de datos
        self._update_data()

    def _setup_styles(self):
        """
        Configura los estilos de labels usando ttk.Style.
        Define estilo base y estilo grande para títulos principales.
        """
        self.style = ttk.Style()
        self.style.configure(
            "TLabel",
            foreground="white",
            background="#121212",
            font=("Consolas", 16, "bold")
        )
        self.style.configure(
            "Big.TLabel",
            font=("Consolas", 20, "bold")
        )

    def _setup_frames(self):
        """
        Crea los frames de la ventana principal y los organiza en una cuadrícula.
        Cada frame tendrá un color de fondo distintivo y borde con relieve.
        """
        colors = ["#ff4c4c", "#4cff4c", "#4c4cff", "#ffb84c", "#ff4cff"]
        self.frames = [tk.Frame(self.root, bg=color, bd=3, relief="ridge") for color in colors]

        # Ubicación de los frames en cuadrícula
        self.frames[0].grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.frames[1].grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.frames[2].grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.frames[3].grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        self.frames[4].grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)

        # Configuración de expansión de filas y columnas
        self.root.rowconfigure([0, 1, 2], weight=1)
        self.root.columnconfigure([0, 1], weight=1)

    def _setup_labels(self):
        """
        Crea y empaqueta los labels para mostrar información del sistema:
        CPU, RAM, Disco, Frecuencia de CPU y Uso por núcleos.
        """
        self.cpu_label = ttk.Label(self.frames[0], text="CPU: 0%", style="Big.TLabel")
        self.cpu_label.pack(expand=True)

        self.ram_label = ttk.Label(self.frames[1], text="RAM: 0%", style="Big.TLabel")
        self.ram_label.pack(expand=True)

        self.disco_label = ttk.Label(self.frames[2], text="Disco: 0%", style="Big.TLabel")
        self.disco_label.pack(expand=True)

        self.freq_label = ttk.Label(self.frames[3], text="CPU Freq: N/A", style="Big.TLabel")
        self.freq_label.pack(expand=True)

        self.cores_label = ttk.Label(self.frames[4], text="Núcleos: 0%", style="Big.TLabel")
        self.cores_label.pack(expand=True, fill="both")

    def _setup_graphs(self):
        """
        Inicializa los gráficos de CPU y RAM usando Matplotlib y los integra con Tkinter.
        Configura color, límites, etiquetas y canvas para la actualización en tiempo real.
        """
        # Gráfico CPU
        self.fig_cpu, self.ax_cpu = plt.subplots(figsize=(4,2), facecolor="#121212")
        self.line_cpu, = self.ax_cpu.plot([], [], color='lime', linewidth=2)
        self.ax_cpu.set_facecolor("#1e1e1e")
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.set_ylabel("CPU %")
        self.ax_cpu.set_xlabel("Frames")
        self.canvas_cpu = FigureCanvasTkAgg(self.fig_cpu, master=self.frames[0])
        self.canvas_cpu.get_tk_widget().pack(fill="both", expand=True)

        # Gráfico RAM
        self.fig_ram, self.ax_ram = plt.subplots(figsize=(4,2), facecolor="#121212")
        self.line_ram, = self.ax_ram.plot([], [], color='orange', linewidth=2)
        self.ax_ram.set_facecolor("#1e1e1e")
        self.ax_ram.set_ylim(0, 100)
        self.ax_ram.set_ylabel("RAM %")
        self.ax_ram.set_xlabel("Frames")
        self.canvas_ram = FigureCanvasTkAgg(self.fig_ram, master=self.frames[1])
        self.canvas_ram.get_tk_widget().pack(fill="both", expand=True)

    def _update_data(self):
        """
        Recupera datos del sistema usando psutil y actualiza:
        - Labels de CPU, RAM, Disco y Frecuencia
        - Uso por núcleos
        - Datos históricos para gráficos
        - Gráficos en tiempo real

        Se llama a sí mismo periódicamente usando root.after para mantener la actualización.
        """
        # Lectura de datos del sistema
        cpu_total = psutil.cpu_percent(interval=0.5)
        ram_percent = psutil.virtual_memory().percent
        disco_percent = psutil.disk_usage('/').percent
        cpu_freq = psutil.cpu_freq()

        # Actualización de labels
        self.cpu_label.config(text=f"CPU: {cpu_total}%")
        self.ram_label.config(text=f"RAM: {ram_percent}%")
        self.disco_label.config(text=f"Disco: {disco_percent}%")
        self.freq_label.config(
            text=f"CPU Freq: {cpu_freq.current:.1f} MHz" if cpu_freq else "CPU Freq: N/A"
        )

        # Uso por núcleos
        cores_usage = psutil.cpu_percent(interval=None, percpu=True)
        cores_text = " | ".join(f"{i+1}:{u}%" for i, u in enumerate(cores_usage))
        self.cores_label.config(text=f"Núcleos: {cores_text}")

        # Actualizar datos históricos
        self.cpu_data.append(cpu_total)
        self.ram_data.append(ram_percent)
        if len(self.cpu_data) > self.MAX_POINTS: self.cpu_data.pop(0)
        if len(self.ram_data) > self.MAX_POINTS: self.ram_data.pop(0)

        # Actualizar gráficos
        self.line_cpu.set_data(range(len(self.cpu_data)), self.cpu_data)
        self.line_ram.set_data(range(len(self.ram_data)), self.ram_data)
        self.ax_cpu.set_xlim(0, self.MAX_POINTS)
        self.ax_ram.set_xlim(0, self.MAX_POINTS)
        self.canvas_cpu.draw()
        self.canvas_ram.draw()

        # Programar próxima actualización
        self.root.after(100, self._update_data)


if __name__ == "__main__":
    # Crear ventana principal y ejecutar la aplicación
    root = tk.Tk()
    app = SystemMonitorApp(root)
    root.mainloop()
