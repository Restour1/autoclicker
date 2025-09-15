import tkinter as tk
import pyautogui
from pynput import mouse
import threading
import time
import keyboard

def add_click_field():
    add_frame = tk.Frame(frame)
    add_frame.pack(fill="x", pady=2)
    x_entry = tk.Entry(add_frame, width=10)
    y_entry = tk.Entry(add_frame, width=10)
    button_entry = tk.Button(
        add_frame, 
        text="Назначить", 
        command=lambda n=len(click_entries): mouse_position(n), 
        width=10
    )
    x_entry.grid(row=0, column=0, padx=5)
    y_entry.grid(row=0, column=1, padx=5)
    button_entry.grid(row=0, column=2, padx=5)
    x_entry.insert(0, "0")
    y_entry.insert(0, "0")
    click_entries.append((x_entry, y_entry))

def mouse_position(numbers):
    global tooltip, coord_active, current_index, listener
    if coord_active:
        stop_tracking()
    else:
        coord_active = True
        current_index = numbers
        tooltip = tk.Toplevel(root)
        tooltip.wm_overrideredirect(True)
        tooltip.attributes("-topmost", True)
        local_label = tk.Label(tooltip, font=("Arial", 12), padx=2, pady=2)
        local_label.pack()
        tooltip.local_label = local_label
        update()
        listener = mouse.Listener(on_click=on_mouse_click)
        listener.start()

def on_mouse_click(x, y, button, pressed):
    global coord_active, tooltip, current_index, listener
    if pressed and coord_active and current_index is not None:
        if button == mouse.Button.left:
            if 0 <= current_index < len(click_entries):
                x_entry, y_entry = click_entries[current_index]
                x_entry.delete(0, tk.END)
                x_entry.insert(0, str(x))
                y_entry.delete(0, tk.END)
                y_entry.insert(0, str(y))
            stop_tracking()

def stop_tracking():
    global coord_active, tooltip, current_index, listener
    coord_active = False
    current_index = None
    if tooltip:
        try:
            tooltip.destroy()
        except:
            pass
        tooltip = None
    if listener:
        try:
            listener.stop()
        except:
            pass
        listener = None

def update():
    global tooltip
    if not coord_active or not tooltip:
        return
    x, y = pyautogui.position()
    tooltip.geometry(f"+{x+5}+{y+15}")
    try:
        tooltip.local_label.config(text=f"X: {x}, Y: {y}")
    except:
        pass
    root.after(50, update)

def click_loop():
    global running
    while running:
        try:
            delay = float(entry.get())
            if delay < 0:
                delay = 0.0
        except Exception:
            delay = 0.1
        for x_entry, y_entry in list(click_entries):
            if not running:
                break
            try:
                x = int(x_entry.get())
                y = int(y_entry.get())
            except Exception:
                continue
            try:
                pyautogui.click(x, y)
            except Exception:
                pass
            if not running:
                break
            time.sleep(delay)

def toggle_clicking(event=None):
    global running, thread
    if running:
        running = False
        button_start.config(text="Старт/Стоп F6")
    else:
        if thread and thread.is_alive():
            return
        running = True
        button_start.config(text="Остановить")
        thread = threading.Thread(target=click_loop, daemon=True)
        thread.start()

def hotkey_listener():
    while True:
        keyboard.wait("F6")
        root.event_generate("<<ToggleClicking>>", when="tail")

click_entries = []
tooltip = None
coord_active = False
current_index = None
listener = None
running = False
thread = None

version = "0.0.5"
root = tk.Tk()
root.title(f"Autoclicker {version}")
root.geometry("520x400")

label = tk.Label(root, text="Задержка между кликами (сек)")
label.pack(padx=10, pady=6)

entry = tk.Entry(root, width=30)
entry.pack(padx=10, pady=4)
entry.insert(0, "0.1")

button_start = tk.Button(root, text="Старт/Стоп F6", command=toggle_clicking)
button_start.pack(pady=10)

frame = tk.Frame(root)
frame.pack(padx=10, pady=10, expand=True)

header = tk.Frame(frame)
header.pack(fill="x")
tk.Label(header, text="X", width=10).grid(row=0, column=0)
tk.Label(header, text="Y", width=10).grid(row=0, column=1)
tk.Label(header, text="Назначить\nкоординату", width=12).grid(row=0, column=2)

button = tk.Button(root, text="Добавить точку", command=add_click_field)
button.pack(pady=10)

root.bind("<<ToggleClicking>>", toggle_clicking)

threading.Thread(target=hotkey_listener, daemon=True).start()

root.mainloop()
