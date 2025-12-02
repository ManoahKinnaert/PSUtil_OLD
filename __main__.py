from tkinter import *
import matplotlib.pyplot as plt 
import matplotlib.animation as animation
from matplotlib import style 

import matplotlib
matplotlib.use("TkAgg")

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import threading
import platform 
import psutil
import time 

plt.style.use('dark_background')
plt.axis([0, 100, 0, 60])

class PSUtil(Tk):
    CPU_USAGE = []
    X1 = []
    RAM_USAGE = []
    X2 = []

    def __init__(self):
        Tk.__init__(self)
        self.config(bg='black')
        self.width, self.height = 800, 650
        x = int((self.winfo_screenwidth() - self.width) / 2)
        y = int((self.winfo_screenheight() - self.height) / 2)
        self.geometry(f'{self.width}x{self.height}+{x}+{y}')
        self.title('PSUtil')

        self.system = platform.uname()

        self.figure, (self.cpu_chart, self.ram_chart) = plt.subplots(
            nrows=1, ncols=2, sharey=True
        )
        self.figure.set_dpi(100)
        self.figure.set_figwidth(10)
        self.figure.set_figheight(4.5)
        self.stop = threading.Event()

        self.top_frame = Frame(self, bg='black')
        self.top_frame.pack(side=TOP, fill=X, pady=10)

        Label(
            self.top_frame, font=('Verdana', 11, 'bold'),
            text=f'System: {self.system.system}', bg='black', fg='white'
        ).grid(row=0, column=0, padx=20, sticky='w')

        Label(
            self.top_frame, font=('Verdana', 11, 'bold'),
            text=f'Architecture: {self.system.machine}', bg='black', fg='white'
        ).grid(row=1, column=0, padx=20, sticky='w')

        self.content_frame = Frame(self, bg='black')
        self.content_frame.pack(fill=BOTH, expand=1)

        self.population = animation.FuncAnimation(self.figure, self.populate_charts, interval=1000)
        self.canvas = FigureCanvasTkAgg(self.figure, self.content_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=BOTH, expand=1, pady=10)

        self.bottom_frame = Frame(self, bg='black')
        self.bottom_frame.pack(side=BOTTOM, fill=X, pady=10)

        self.cpu_lbl = Label(
            self.bottom_frame, font=('Verdana', 13, 'bold'),
            text=f'CPU Usage(%): ', bg='black', fg='white'
        )
        self.cpu_lbl.pack(side=LEFT, padx=20)

        self.ram_lbl = Label(
            self.bottom_frame, font=('Verdana', 13, 'bold'),
            text=f'RAM Usage(%): ', bg='black', fg='white'
        )
        self.ram_lbl.pack(side=RIGHT, padx=20)

        self.start()

        self.protocol("WM_DELETE_WINDOW", self.quit_psutil)
        self.mainloop()

    def start(self):
        self.stop.clear()
        threading.Thread(target=self.pull_data, daemon=True).start()

    def quit_psutil(self):
        self.stop.set()
        self.destroy()
        exit()

    def pull_data(self):
        while not self.stop.is_set():
            self.CPU_USAGE.append(psutil.cpu_percent())
            self.RAM_USAGE.append(float(psutil.virtual_memory().percent))
            self.X1 = list(range(len(self.CPU_USAGE)))
            self.X2 = list(range(len(self.RAM_USAGE)))
            time.sleep(1)
        return

    def populate_charts(self, i):
        try:
            self.cpu_chart.clear()
            self.ram_chart.clear()

            self.cpu_chart.plot(self.X1, self.CPU_USAGE, color='red', label='CPU Usage')
            self.cpu_chart.set_xlabel('time (s)')
            self.cpu_chart.set_ylabel('Percent (%)')

            self.ram_chart.plot(self.X2, self.RAM_USAGE, color='blue', label='RAM Usage')
            self.ram_chart.set_xlabel('time (s)')
            self.ram_chart.set_ylabel('Percent (%)')

            self.cpu_chart.set_ylim(0, 100)
            self.ram_chart.set_ylim(0, 100)

            self.cpu_chart.set_yticks(range(0, 101, 10))
            self.ram_chart.set_yticks(range(0, 101, 10))

            self.cpu_chart.grid(True, alpha=0.2)
            self.ram_chart.grid(True, alpha=0.2)

            self.cpu_lbl.config(text=f'CPU Usage(%): {self.CPU_USAGE[-1]} %')
            self.ram_lbl.config(text=f'RAM Usage(%): {self.RAM_USAGE[-1]} %')

        except Exception:
            self.CPU_USAGE = []
            self.RAM_USAGE = []
            self.X1 = []
            self.X2 = []

if __name__ == '__main__':
    PSUtil()