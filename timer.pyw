"""Simple desktop work timer. Run with: python timer.pyw"""
import ctypes
import ctypes.util
import json
import os
import sys
import time
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk

DATA_DIR = Path(__file__).with_name("data")  # data/2026/12.json = December
LOG_FILE = Path(__file__).with_name("work_log.json")  # old single-file log
SESSION_FILE = LOG_FILE.with_name("current_session.json")  # for recovery
AUTOSAVE_EVERY = 60  # seconds
ON_WINDOWS = sys.platform == "win32"
STARTUP_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
STARTUP_NAME = "WorkTimer"
ICON_DIR = Path(__file__).parent  # timer.ico / timer.png live next to this file
IDLE_LIMIT = 5 * 60  # pause after this many seconds without keyboard or mouse
NO_PROJECT_TEXT = "- Select the Project -"  # first item of the dropdown, always
BAR_TRACK, BAR_EDGE = "#c3c9cf", "#8a939c"  # the grey bar
BAR_FILL = {"running": "#2e9e4f", "paused": "#e0a800", "idle": "#6f8191"}


def format_time(seconds):
    hours, rest = divmod(int(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours:02}:{minutes:02}:{secs:02}"


def make_idle_reader():
    """Return a function giving seconds since the last keyboard or mouse input.

    Returns None if this computer doesn't support it.
    """
    try:
        if sys.platform == "win32":
            class LastInput(ctypes.Structure):
                _fields_ = [("size", ctypes.c_uint), ("tick", ctypes.c_uint)]

            info = LastInput(ctypes.sizeof(LastInput))
            user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32

            def read():
                if not user32.GetLastInputInfo(ctypes.byref(info)):
                    return 0
                # The mask handles the millisecond counter wrapping around
                return ((kernel32.GetTickCount() - info.tick) & 0xFFFFFFFF) / 1000

        elif sys.platform == "darwin":
            quartz = ctypes.CDLL("/System/Library/Frameworks/"
                                 "ApplicationServices.framework/ApplicationServices")
            since = quartz.CGEventSourceSecondsSinceLastEventType
            since.argtypes = [ctypes.c_int32, ctypes.c_uint32]
            since.restype = ctypes.c_double

            def read():
                return since(0, 0xFFFFFFFF)  # any input event in this session

        else:  # Linux with X11
            if os.environ.get("XDG_SESSION_TYPE") == "wayland":
                return None

            class Info(ctypes.Structure):
                _fields_ = [("window", ctypes.c_ulong), ("state", ctypes.c_int),
                            ("kind", ctypes.c_int), ("since", ctypes.c_ulong),
                            ("idle", ctypes.c_ulong), ("mask", ctypes.c_ulong)]

            x11 = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
            xss = ctypes.CDLL(ctypes.util.find_library("Xss") or "libXss.so.1")
            x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            x11.XOpenDisplay.restype = ctypes.c_void_p
            x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
            x11.XDefaultRootWindow.restype = ctypes.c_ulong
            xss.XScreenSaverQueryExtension.argtypes = [
                ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                ctypes.POINTER(ctypes.c_int)]
            xss.XScreenSaverQueryInfo.argtypes = [
                ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(Info)]

            display = x11.XOpenDisplay(None)
            event, error = ctypes.c_int(), ctypes.c_int()
            if not display or not xss.XScreenSaverQueryExtension(
                    display, ctypes.byref(event), ctypes.byref(error)):
                return None
            window = x11.XDefaultRootWindow(display)
            info = Info()

            def read():
                if not xss.XScreenSaverQueryInfo(display, window, ctypes.byref(info)):
                    return 0
                return info.idle / 1000

        read()  # make sure it works before relying on it
        return read
    except (OSError, AttributeError):
        return None


def write_json(path, data):
    # Write to a temporary file first so a crash can't damage the real one
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(path)


def load_projects():
    """The saved projects: [{"id": 1, "name": "...", "archived": false,
    "duration": 30}], where duration is the daily goal in minutes (or null).

    Returns [] if there is no file yet; raises if the file is damaged.
    """
    path = DATA_DIR / "projects.json"
    if not path.exists():
        return []
    projects = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(projects, list):
        raise ValueError("projects.json should contain a list")
    for project in projects:
        goal = project.get("duration")  # minutes; missing in older files
        if not (isinstance(project["id"], int) and isinstance(project["name"], str)
                and isinstance(project["archived"], bool)
                and (goal is None or (isinstance(goal, int)
                                      and not isinstance(goal, bool)
                                      and 1 <= goal <= 1440))):
            raise ValueError("a project in projects.json is not valid")
    return projects


def save_projects(projects):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_json(DATA_DIR / "projects.json", projects)


def month_file(year, month):
    return DATA_DIR / str(year) / f"{month}.json"


def parse_duration(text):
    """"01:30:05" -> seconds."""
    hours, minutes, seconds = (int(n) for n in text.split(":"))
    return hours * 3600 + minutes * 60 + seconds


def parse_goal(text):
    """Minutes typed in Settings -> a whole number, or None if left empty.

    Raises ValueError for anything else (letters, decimals, 0, over a day).
    """
    text = text.strip()
    if not text:
        return None
    if not (text.isascii() and text.isdigit()) or not 1 <= int(text) <= 1440:
        raise ValueError(text)
    return int(text)


def saved_seconds_today(project_id):
    """Time already saved today for one project, from today's month file."""
    today = date.today()
    try:
        entries = json.loads(month_file(today.year, today.month)
                             .read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    total = 0
    for entry in entries if isinstance(entries, list) else []:
        try:
            if (entry["date"] == today.isoformat()
                    and entry.get("project_id") == project_id):
                total += parse_duration(entry["duration"])
        except (KeyError, ValueError, TypeError, AttributeError):
            continue  # skip an entry that can't be read
    return total


def migrate_old_log():
    """Move sessions from the old work_log.json into the monthly files.

    The old file is renamed, not deleted, once everything is copied.
    """
    if not LOG_FILE.exists():
        return
    try:
        groups = {}
        for entry in json.loads(LOG_FILE.read_text(encoding="utf-8")):
            day = datetime.strptime(entry["date"], "%Y-%m-%d")
            groups.setdefault((day.year, day.month), []).append(entry)
        merged = {}
        for (year, month), entries in groups.items():
            path = month_file(year, month)
            existing = (json.loads(path.read_text(encoding="utf-8"))
                        if path.exists() else [])
            merged[path] = existing + [e for e in entries if e not in existing]
        for path, sessions in merged.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            write_json(path, sessions)
        LOG_FILE.replace(LOG_FILE.with_name("work_log.migrated.json"))
    except (OSError, ValueError, KeyError, TypeError):
        pass  # leave the old file alone and try again next time


def startup_command():
    """The command Windows runs at login: this script, without a console."""
    python = Path(sys.executable)
    quiet = python.with_name("pythonw.exe")  # pythonw has no console window
    if quiet.exists():
        python = quiet
    return f'"{python}" "{Path(__file__).resolve()}"'


def startup_enabled():
    if not ON_WINDOWS:
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_KEY, 0,
                            winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, STARTUP_NAME)
        return True
    except OSError:
        return False


def set_startup(enabled):
    """Add or remove this timer from the apps that start with Windows."""
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_KEY, 0,
                        winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, STARTUP_NAME, 0, winreg.REG_SZ,
                              startup_command())
        else:
            try:
                winreg.DeleteValue(key, STARTUP_NAME)
            except FileNotFoundError:
                pass  # already off


class Timer:
    def __init__(self, root):
        self.root = root
        self.elapsed = 0.0       # seconds counted before the last pause
        self.resumed_at = None   # set only while the timer is running
        self.started = None      # date and time the session began
        self.ended = None        # set only for a recovered session
        self.last_autosave = 0.0
        self.pauses = []         # finished pauses: (kind, start, end)
        self.open_pause = None   # (kind, start) while paused
        self.idle_seconds = make_idle_reader()
        self.last_tick = (time.monotonic(), time.time())
        self.projects = []       # [{"id", "name", "archived"}]
        self.projects_error = None
        self.project_id = None   # the chosen project, or the session's project
        self.today = None        # the day "saved today" was last read for
        self.today_saved = 0     # seconds already saved today for the project
        self.state = "idle"

        root.title("Work Timer" if self.idle_seconds else
                   "Work Timer (no auto-pause)")
        root.resizable(False, False)
        root.attributes("-topmost", True)  # stay above other windows
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.icon_image = None
        self.set_icon()

        # Status strip: green RUNNING, yellow PAUSED, grey IDLE. It is always
        # the same size, so the window never changes size or moves.
        self.banner = tk.Label(root, font=("Segoe UI", 11, "bold"))
        self.banner.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.gear = tk.Button(root, text="\u2699", bd=0, padx=4, pady=0,
                              relief="flat", font=("Segoe UI Symbol", 11),
                              command=self.open_settings)
        self.gear.place(relx=1.0, x=-2, y=0, anchor="ne")
        self.settings_window = None
        self.project_list = None
        self.show_status("idle")

        self.project_var = tk.StringVar()
        self.combo = ttk.Combobox(root, textvariable=self.project_var,
                                  state="readonly", width=26)
        self.combo.grid(row=1, column=0, columnspan=2, padx=15, pady=(8, 0),
                        sticky="ew")
        self.combo.bind("<<ComboboxSelected>>", self.on_project_chosen)

        # Today's progress towards the project's daily goal
        self.bar = tk.Canvas(root, height=18, width=100, highlightthickness=0)
        self.bar.grid(row=2, column=0, columnspan=2, padx=15, pady=(12, 3),
                      sticky="ew")
        self.bar.bind("<Configure>", lambda event: self.show_progress())
        texts = tk.Frame(root)
        texts.grid(row=3, column=0, columnspan=2, padx=15, pady=(0, 12), sticky="ew")
        texts.columnconfigure(1, weight=1)
        self.done_text = tk.Label(texts, anchor="w", font=("Segoe UI", 10, "bold"))
        self.done_text.grid(row=0, column=0, sticky="w")
        self.goal_text = tk.Label(texts, anchor="e", font=("Segoe UI", 10))
        self.goal_text.grid(row=0, column=1, sticky="e")

        self.start_button = tk.Button(root, text="Start", width=8, command=self.toggle)
        self.start_button.grid(row=4, column=0, padx=5, pady=(0, 10))
        self.stop_button = tk.Button(root, text="Stop", width=8, command=self.stop)
        self.stop_button.grid(row=4, column=1, padx=5, pady=(0, 10))

        self.read_projects()
        self.recover()
        self.refresh_projects()

        # Open near the top-right corner of the screen
        root.update_idletasks()
        x = root.winfo_screenwidth() - root.winfo_reqwidth() - 30
        root.geometry(f"+{x}+30")

        self.tick()

    def set_icon(self):
        """Use timer.ico (Windows) or timer.png from this folder, if present.

        It applies to the Settings window too. Without the
        files, or if they can't be loaded, the default icon is kept.
        """
        try:
            if ON_WINDOWS and (ICON_DIR / "timer.ico").exists():
                self.root.iconbitmap(default=str(ICON_DIR / "timer.ico"))
            elif (ICON_DIR / "timer.png").exists():
                self.icon_image = tk.PhotoImage(file=str(ICON_DIR / "timer.png"))
                self.root.iconphoto(True, self.icon_image)
        except tk.TclError:
            pass

    def show_status(self, state, text=None):
        self.state = state
        look = {"running": ("RUNNING", "#2e9e4f", "white"),
                "paused": ("PAUSED", "yellow", "black"),
                "idle": ("IDLE", "#c8c8c8", "#444444")}[state]
        self.banner.config(text=text or look[0], bg=look[1], fg=look[2])
        self.gear.config(bg=look[1], fg=look[2], activebackground=look[1],
                         activeforeground=look[2])
        if hasattr(self, "bar"):
            self.show_progress()  # the bar's colour follows the state

    # ----- projects -----
    def read_projects(self):
        try:
            self.projects = load_projects()
            self.projects_error = None
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.projects = []
            self.projects_error = str(error) or type(error).__name__

    def active_projects(self):
        return [p for p in self.projects if not p["archived"]]

    def project_name(self, project_id):
        return next((p["name"] for p in self.projects
                     if p["id"] == project_id), None)

    def show_project(self):
        if self.project_id is not None:
            text = self.project_name(self.project_id) or f"Project {self.project_id}"
        elif self.started is not None:
            text = "No project"  # a session recovered from an older version
        elif self.projects_error:
            text = "Projects unavailable (see Settings)"
        elif not self.active_projects():
            text = "Add a project in Settings"
        else:
            text = NO_PROJECT_TEXT
        self.project_var.set(text)

    def refresh_projects(self):
        """Update the dropdown and buttons after projects or the session change."""
        active = self.active_projects()
        # The first item always lets you go back to "no project"
        self.combo["values"] = [NO_PROJECT_TEXT] + [p["name"] for p in active]
        if self.started is None and self.project_id not in [p["id"] for p in active]:
            self.project_id = None  # it was archived: choose again
        self.refresh_today()
        self.show_project()
        self.update_controls()

    def update_controls(self):
        if self.started is not None:  # a session is running or paused
            self.stop_button.grid()
            self.start_button.grid_configure(columnspan=1)
            self.start_button.config(state="normal")
            self.combo.config(state="disabled")  # can't switch project mid-session
        else:  # idle: nothing to stop, and Start needs a project
            self.stop_button.grid_remove()
            self.start_button.grid_configure(columnspan=2)
            self.start_button.config(
                state="normal" if self.project_id is not None else "disabled")
            self.combo.config(state="readonly")
        self.show_progress()

    def goal_minutes(self):
        """The chosen project's daily goal in minutes, or None."""
        return next((p.get("duration") for p in self.projects
                     if p["id"] == self.project_id), None)

    def refresh_today(self):
        """Read again what has already been saved today for the project."""
        self.today = date.today()
        self.today_saved = (saved_seconds_today(self.project_id)
                            if self.project_id is not None else 0)

    def session_seconds_today(self):
        """The part of the current session that falls on today."""
        if self.started is None:
            return 0
        total = self.total()
        if self.started.date() == date.today():
            return total
        if self.resumed_at is None:
            return 0  # an older paused session belongs to the day it started
        midnight = datetime.combine(date.today(), datetime.min.time())
        return min(total, (datetime.now() - midnight).total_seconds())

    def progress(self):
        """(time covered, goal, how full the bar is) as shown right now."""
        if self.project_id is None and self.started is None:
            return "", "", 0.0
        if self.today != date.today():  # a new day: start again from zero
            self.refresh_today()
        covered = self.today_saved + self.session_seconds_today()
        minutes, seconds = divmod(int(covered), 60)
        done = f"{minutes}:{seconds:02d}m"
        goal = self.goal_minutes()
        if goal is None:
            return done, "", 0.0
        percent = int(covered * 100 // (goal * 60))
        if percent <= 100:  # past 100% only the time keeps going
            done += f"  {percent}%"
        return done, f"{goal}m", min(1.0, covered / (goal * 60))

    def show_progress(self):
        done, goal, fraction = self.progress()
        self.done_text.config(text=done or " ")
        self.goal_text.config(text=goal or " ")
        bar = self.bar
        width, height = bar.winfo_width(), bar.winfo_height()
        bar.delete("all")
        bar.create_rectangle(0, 0, width - 1, height - 1, fill=BAR_TRACK,
                             outline=BAR_EDGE)
        if fraction > 0:
            bar.create_rectangle(1, 1, 1 + int((width - 3) * fraction), height - 2,
                                 fill=BAR_FILL[self.state], outline="")

    def select_project(self, project_id):
        """Choose a project, or None to go back to "- Select the Project -"."""
        if self.started is None and (
                project_id is None
                or project_id in [p["id"] for p in self.active_projects()]):
            self.project_id = project_id
            self.refresh_today()
            self.show_project()
            self.update_controls()

    def on_project_chosen(self, event=None):
        index = self.combo.current()  # 0 is "- Select the Project -"
        active = self.active_projects()
        if index == 0:
            self.select_project(None)
        elif 1 <= index <= len(active):
            self.select_project(active[index - 1]["id"])
        self.combo.selection_clear()

    def commit_projects(self, projects):
        """Save a changed project list, then show it. False if saving failed."""
        try:
            save_projects(projects)
        except OSError as error:
            messagebox.showerror("Could not save projects", str(error),
                                 parent=self.settings_window)
            return False
        self.projects = projects
        self.render_projects()
        self.refresh_projects()
        return True

    def submit_project(self):
        """The Add button, or Save while editing a project."""
        name = self.name_var.get().strip()
        window = self.settings_window
        if not name:
            messagebox.showwarning("Project name", "Type a project name first.",
                                   parent=window)
            return
        try:
            duration = parse_goal(self.duration_var.get())
        except ValueError:
            messagebox.showwarning(
                "Duration",
                "Type the duration as a whole number of minutes, from 1 to 1440.\n"
                "For example 30 is half an hour and 60 is one hour.\n"
                "Leave it empty for no daily goal.", parent=window)
            return
        if any(p["name"].lower() == name.lower() and p["id"] != self.edit_id
               for p in self.projects):
            messagebox.showwarning("Project name",
                                   "A project with that name already exists.",
                                   parent=window)
            return
        projects = [dict(p) for p in self.projects]
        if self.edit_id is None:
            new_id = max((p["id"] for p in projects), default=0) + 1
            projects.append({"id": new_id, "name": name, "archived": False,
                             "duration": duration})
        else:  # the id stays the same, only the name and duration change
            for project in projects:
                if project["id"] == self.edit_id:
                    project["name"] = name
                    project["duration"] = duration
        if self.commit_projects(projects):
            self.cancel_edit()
            self.name_entry.focus_set()

    def start_edit(self, project):
        self.edit_id = project["id"]
        self.name_var.set(project["name"])
        self.duration_var.set(str(project.get("duration") or ""))
        self.add_button.config(text="Save")
        self.cancel_button.grid()
        self.name_entry.focus_set()
        self.name_entry.select_range(0, "end")

    def cancel_edit(self):
        self.edit_id = None
        self.name_var.set("")
        self.duration_var.set("")
        self.add_button.config(text="Add")
        self.cancel_button.grid_remove()

    def set_archived(self, project_id, archived):
        projects = [dict(p) for p in self.projects]
        for project in projects:
            if project["id"] == project_id:
                project["archived"] = archived
        self.commit_projects(projects)

    def render_projects(self):
        if self.settings_window is None or self.project_list is None:
            return
        for widget in self.project_list.winfo_children():
            widget.destroy()
        if not self.projects:
            tk.Label(self.project_list, text="No projects yet.",
                     fg="#666666").grid(row=0, column=0, padx=5, pady=5)
        for row, project in enumerate(self.projects):
            self.add_row(self.project_list, row, project)

    def add_row(self, parent, row, project):
        archived = project["archived"]
        colour = "#888888" if archived else "black"
        name = project["name"] + ("  (archived)" if archived else "")
        goal = project.get("duration")
        tk.Label(parent, text=str(project["id"]), width=3, anchor="e",
                 fg=colour).grid(row=row, column=0)
        tk.Label(parent, text=name, width=22, anchor="w", fg=colour).grid(
            row=row, column=1, padx=5)
        tk.Label(parent, text=f"{goal} min" if goal else "not set", width=8,
                 anchor="e", fg="#888888" if archived or not goal else "black").grid(
            row=row, column=2, padx=(0, 8))
        tk.Button(parent, text="Edit", width=6,
                  command=lambda: self.start_edit(project)).grid(
            row=row, column=3, pady=1)
        tk.Button(parent, text="Restore" if archived else "Archive", width=8,
                  command=lambda: self.set_archived(
                      project["id"], not project["archived"])).grid(
            row=row, column=4, padx=(4, 0), pady=1)

    def build_project_form(self, box):
        form = tk.Frame(box)
        form.grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar()
        self.duration_var = tk.StringVar()
        tk.Label(form, text="Project name", anchor="w").grid(
            row=0, column=0, sticky="w")
        tk.Label(form, text="Duration (min)", anchor="w").grid(
            row=0, column=1, sticky="w", padx=(5, 0))
        self.name_entry = tk.Entry(form, textvariable=self.name_var, width=24)
        self.name_entry.grid(row=1, column=0, padx=(0, 5))
        self.duration_entry = tk.Entry(form, textvariable=self.duration_var, width=8)
        self.duration_entry.grid(row=1, column=1, padx=(5, 8))
        for entry in (self.name_entry, self.duration_entry):
            entry.bind("<Return>", lambda event: self.submit_project())
        self.add_button = tk.Button(form, text="Add", width=6,
                                    command=self.submit_project)
        self.add_button.grid(row=1, column=2)
        self.cancel_button = tk.Button(form, text="Cancel", width=6,
                                       command=self.cancel_edit)
        self.cancel_button.grid(row=1, column=3, padx=(5, 0))
        self.cancel_button.grid_remove()  # only while editing

        holder = tk.Frame(box)
        holder.grid(row=1, column=0, pady=(8, 0))
        # Size the list from a real row, so the window never changes width
        probe = tk.Frame(holder)
        self.add_row(probe, 0, {"id": 99, "name": "", "archived": False})
        probe.update_idletasks()
        width = probe.winfo_reqwidth()
        probe.destroy()
        header = tk.Frame(holder)
        header.grid(row=0, column=0, sticky="w")
        for column, (text, chars, anchor, pad) in enumerate((
                ("#", 3, "e", 0), ("Project", 22, "w", 5), ("Duration", 8, "e", 0))):
            tk.Label(header, text=text, width=chars, anchor=anchor, fg="#666666",
                     font=("Segoe UI", 9, "bold")).grid(
                row=0, column=column, padx=(pad, pad if column != 2 else 8))
        canvas = tk.Canvas(holder, width=width, height=150, highlightthickness=0)
        scrollbar = tk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=1, column=0)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.project_list = tk.Frame(canvas)
        canvas.create_window((0, 0), window=self.project_list, anchor="nw")
        self.project_list.bind(
            "<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))

        def wheel(event):
            if self.project_list.winfo_height() > canvas.winfo_height():
                up = event.delta > 0 or event.num == 4
                canvas.yview_scroll(-1 if up else 1, "units")

        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.settings_window.bind(sequence, wheel)
        self.render_projects()

    def open_settings(self):
        if self.settings_window is not None:
            self.settings_window.lift()
            return
        top = self.settings_window = tk.Toplevel(self.root)
        top.title("Settings")
        top.resizable(False, False)
        top.attributes("-topmost", True)
        top.transient(self.root)
        top.protocol("WM_DELETE_WINDOW", self.close_settings)

        box = tk.LabelFrame(top, text="Projects", padx=10, pady=8)
        box.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="ew")
        self.edit_id = None
        if self.projects_error:
            # Don't offer changes: saving would overwrite the damaged file
            tk.Label(box, fg="#b00020", justify="left", wraplength=400,
                     text="Projects can't be changed because data/projects.json "
                          "can't be read. Fix or rename that file, then reopen "
                          "Settings.\n\n" + self.projects_error).grid(
                row=0, column=0, sticky="w")
        else:
            self.build_project_form(box)

        self.startup_var = tk.BooleanVar(value=startup_enabled())
        check = tk.Checkbutton(top, text="Start Work Timer when Windows starts",
                               variable=self.startup_var,
                               command=self.change_startup)
        check.grid(row=1, column=0, padx=15, pady=(5, 5), sticky="w")
        if not ON_WINDOWS:
            check.config(state="disabled")
            tk.Label(top, text="Only available on Windows.", fg="#666666").grid(
                row=2, column=0, padx=15, sticky="w")
        tk.Button(top, text="Close", width=8, command=self.close_settings).grid(
            row=3, column=0, pady=15)

        self.place_beside_timer(top)

    def place_beside_timer(self, top):
        # Open beside the timer, not on top of it and not off the screen
        top.update_idletasks()
        w, h = top.winfo_reqwidth(), top.winfo_reqheight()
        x = self.root.winfo_rootx() - w - 10  # to the left of the timer
        if x < 0:  # no room: try the right-hand side, else just fit on screen
            right = self.root.winfo_rootx() + self.root.winfo_width() + 10
            x = right if right + w <= self.root.winfo_screenwidth() else 0
        y = min(max(0, self.root.winfo_rooty()),
                max(0, self.root.winfo_screenheight() - h - 60))
        top.geometry(f"+{x}+{y}")

    def change_startup(self):
        wanted = self.startup_var.get()
        try:
            set_startup(wanted)
        except OSError as error:
            self.startup_var.set(not wanted)
            messagebox.showerror("Could not change setting",
                                 f"Windows refused the change.\n\n{error}",
                                 parent=self.settings_window)

    def close_settings(self):
        if self.settings_window is not None:
            self.settings_window.destroy()
            self.settings_window = None
            self.project_list = None

    def total(self, now=None):
        if self.resumed_at is None:
            return self.elapsed
        return self.elapsed + (now or time.monotonic()) - self.resumed_at

    def toggle(self):
        """Start, pause or resume."""
        if self.resumed_at is None:
            self.started = self.started or datetime.now()
            self.close_pause()
            self.resumed_at = time.monotonic()
            self.ended = None
            self.start_button.config(text="Pause")
            self.show_status("running")
            self.update_controls()
            self.autosave()
        else:
            self.pause()

    def pause(self, kind="manual", at=None, since=None):
        """Pause now, or count time only up to the monotonic time "at".

        kind is "manual" (button) or "idle" (automatic). "since" is the
        wall-clock moment the pause really began, if that was earlier.
        """
        if self.resumed_at is not None:
            self.elapsed = self.total(at)
            self.resumed_at = None
            if kind != "stop":  # stopping is not a pause worth recording
                self.open_pause = (kind, since or datetime.now())
            self.start_button.config(text="Resume")
            self.show_status("paused", "PAUSED" if kind == "manual"
                             else "PAUSED (inactive)")
            self.autosave()

    def close_pause(self, end=None):
        """Record the pause that is ending now (resume or stop)."""
        if self.open_pause:
            kind, start = self.open_pause
            self.open_pause = None
            end = end or datetime.now()
            if (end - start).total_seconds() >= 1:
                self.pauses.append((kind, start, end))

    def stop(self):
        """Save the session and reset. Returns False if saving failed."""
        self.pause("stop")
        self.close_pause(self.ended)
        if self.elapsed >= 1:
            try:
                self.save()
            except (OSError, ValueError) as error:
                messagebox.showerror(
                    "Could not save",
                    "Check that this month's file in the data folder is not "
                    "damaged or open in another program, then press Stop again."
                    f"\n\n{error}",
                    parent=self.root)
                return False
        try:
            SESSION_FILE.unlink(missing_ok=True)
        except OSError:
            pass
        self.elapsed = 0.0
        self.started = None
        self.ended = None
        self.pauses = []
        self.open_pause = None
        self.start_button.config(text="Start")
        self.show_status("idle")
        self.project_id = None  # back to "- Select the Project -", Start disabled
        self.refresh_projects()
        return True

    def save(self):
        # A session goes in the file of the month it started in
        path = month_file(self.started.year, self.started.month)
        path.parent.mkdir(parents=True, exist_ok=True)
        sessions = []
        if path.exists():
            sessions = json.loads(path.read_text(encoding="utf-8"))
        def pause_total(kind):
            return format_time(sum((end - start).total_seconds()
                                   for k, start, end in self.pauses if k == kind))

        sessions.append({
            "date": self.started.strftime("%Y-%m-%d"),
            "project_id": self.project_id,
            "project": self.project_name(self.project_id),
            "start": self.started.strftime("%H:%M:%S"),
            "end": (self.ended or datetime.now()).strftime("%H:%M:%S"),
            "duration": format_time(self.elapsed),
            "manual_pause": pause_total("manual"),
            "idle_pause": pause_total("idle"),
            "pauses": [{
                "type": kind,
                "start": start.strftime("%H:%M:%S"),
                "end": end.strftime("%H:%M:%S"),
                "duration": format_time((end - start).total_seconds()),
            } for kind, start, end in self.pauses],
        })
        write_json(path, sessions)

    def autosave(self):
        """Record the unfinished session so it survives a crash or shutdown."""
        self.last_autosave = time.monotonic()
        try:
            write_json(SESSION_FILE, {
                "started": self.started.isoformat(),
                "saved": (self.ended or datetime.now()).isoformat(),
                "elapsed": self.total(),
                "project_id": self.project_id,
                "pauses": [[kind, start.isoformat(), end.isoformat()]
                           for kind, start, end in self.pauses],
            })
        except OSError:
            pass  # try again at the next auto-save

    def recover(self):
        """Bring back an unfinished session, paused."""
        try:
            data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
            started = datetime.fromisoformat(data["started"])
            ended = datetime.fromisoformat(data["saved"])
            elapsed = float(data["elapsed"])
        except (OSError, ValueError, KeyError, TypeError):
            return  # nothing usable to recover
        try:
            pauses = [(k, datetime.fromisoformat(a), datetime.fromisoformat(b))
                      for k, a, b in data.get("pauses", [])]
        except (ValueError, TypeError):
            pauses = []  # keep the time even if the pause list is damaged
        if elapsed >= 1:
            self.started, self.ended, self.elapsed = started, ended, elapsed
            self.pauses = pauses
            project_id = data.get("project_id")
            self.project_id = project_id if isinstance(project_id, int) else None
            self.start_button.config(text="Resume")
            self.show_status("paused")

    def check_inactivity(self):
        last_monotonic, last_wall = self.last_tick
        self.last_tick = (time.monotonic(), time.time())
        if self.resumed_at is None:
            return
        if self.last_tick[1] - last_wall >= IDLE_LIMIT:
            # The computer was asleep: don't count the gap
            self.pause("idle", at=max(last_monotonic, self.resumed_at),
                       since=datetime.fromtimestamp(last_wall))
        elif self.idle_seconds and self.idle_seconds() >= IDLE_LIMIT:
            self.pause("idle")

    def tick(self):
        self.check_inactivity()
        if (self.resumed_at is not None
                and time.monotonic() - self.last_autosave >= AUTOSAVE_EVERY):
            self.autosave()
        self.show_progress()
        self.root.after(200, self.tick)

    def close(self):
        if self.stop():  # don't lose a session when the window is closed
            self.root.destroy()


if __name__ == "__main__":
    migrate_old_log()
    if ON_WINDOWS:
        try:  # lets the taskbar show our icon instead of Python's
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "WorkTimer.Desktop")
        except (AttributeError, OSError):
            pass
    window = tk.Tk()
    Timer(window)
    window.mainloop()
