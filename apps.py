import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import subprocess
import threading

# Office applications
office_apps = {
    "Word": "WINWORD.EXE",
    "Excel": "EXCEL.EXE",
    "PowerPoint": "POWERPNT.EXE",
    "Outlook": "OUTLOOK.EXE",
    "OneNote": "ONENOTE.EXE",
    "Access": "MSACCESS.EXE",
    "Publisher": "MSPUB.EXE",
    "Teams": "Teams.exe",
    "Lync": "LYNC.EXE",
    "Groove": "GROOVE.EXE",
    "OneDrive": "OneDrive.exe",
}

# Common Office installation paths
search_paths = [
    r"C:\Program Files\Microsoft Office",
    r"C:\Program Files (x86)\Microsoft Office",
    r"C:\Program Files\Microsoft Office\root\Office16",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16",
    os.environ.get("LOCALAPPDATA", "") + r"\Microsoft\OneDrive",
]

# PyInstaller compatibility
def resource_path(relative_path):
    try:
        return os.path.join(sys._MEIPASS, relative_path)
    except Exception:
        return os.path.join(os.path.abspath("."), relative_path)

def is_installed(exe_name):
    for path in search_paths:
        for root, dirs, files in os.walk(path):
            if exe_name in files:
                return True
    return False

def save_config(selected_apps):
    xml_path = resource_path(os.path.join("files", "setup.xml"))
    tree = ET.parse(xml_path)
    root = tree.getroot()

    for elem in root.findall(".//ExcludeApp"):
        root.find(".//Product").remove(elem)

    product_node = root.find(".//Product")
    if product_node is not None:
        for app in office_apps:
            if app not in selected_apps:
                ET.SubElement(product_node, "ExcludeApp", ID=app)

    rough_string = ET.tostring(root, encoding="utf-8")
    reparsed = minidom.parseString(rough_string)
    pretty_xml = reparsed.toprettyxml(indent="  ")

    with open(xml_path, "w", encoding="utf-8") as f:
        lines = [line for line in pretty_xml.split("\n") if line.strip()]
        f.write("\n".join(lines))

    messagebox.showinfo("Saved", "setup.xml has been updated.")

def run_setup():
    setup_exe = resource_path(os.path.join("files", "setup.exe"))
    setup_xml = resource_path(os.path.join("files", "setup.xml"))
    if os.path.exists(setup_exe) and os.path.exists(setup_xml):
        subprocess.run([setup_exe, "/configure", setup_xml], cwd=os.path.dirname(setup_exe))

def run_activation():
    activation_cmd = resource_path(os.path.join("Ohook_Activation_AIO_auto.cmd"))
    if os.path.exists(activation_cmd):
        subprocess.run(["cmd", "/c", activation_cmd], cwd=os.path.dirname(activation_cmd))

def remove_modern_outlook():
    try:
        ps_cmd = 'Get-AppxPackage *outlook* | Remove-AppxPackage'
        subprocess.run(["powershell", "-Command", ps_cmd], check=True)
        messagebox.showinfo("Done", "Modern Outlook has been removed.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to remove Outlook: {str(e)}")

def launch_gui():
    root = tk.Tk()
    root.title("Office Installer")
    root.geometry("500x580")
    root.resizable(False, False)

    # Labels
    tk.Label(root, text="Office 365 ProPlus Retail", font=("Segoe UI", 12, "bold")).pack(pady=10)
    tk.Label(root, text="Select apps to install (unchecked = excluded)", font=("Segoe UI", 10)).pack(pady=10)

    checkboxes = {}
    for app, exe in office_apps.items():
        var = tk.BooleanVar(value=is_installed(exe))
        cb = ttk.Checkbutton(root, text=app, variable=var)
        cb.pack(anchor='w', padx=20)
        checkboxes[app] = var

    def on_save():
        selected = [app for app, var in checkboxes.items() if var.get()]
        save_config(selected)

    # Buttons
    ttk.Button(root, text="💾 Save setup.xml", command=on_save).pack(pady=(10, 5))
    ttk.Button(root, text="🛠 Install Office", command=lambda: threading.Thread(target=run_setup, daemon=True).start()).pack(pady=5)
    ttk.Button(root, text="🔑 Activate Office", command=lambda: threading.Thread(target=run_activation, daemon=True).start()).pack(pady=5)
    ttk.Button(root, text="🧹 Remove Modern Outlook", command=lambda: threading.Thread(target=remove_modern_outlook, daemon=True).start()).pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    launch_gui()
