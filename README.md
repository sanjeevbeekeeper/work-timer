<p align="center">
  <img src="timer.png" alt="Work Timer icon: a green stopwatch" width="120">
</p>

# Work Timer

**A tiny stopwatch that sits on your desktop and keeps track of how long you work on each of your projects.**

You pick what you are working on, press **Start**, and the timer counts. When you press **Stop**, your time is saved on your own computer. That's it. No account, no internet, nothing is sent anywhere.

![The Work Timer window while it is running](images/12-running.png)

---

## Contents

- [What is Work Timer?](#what-is-work-timer)
- [Quick start](#quick-start)
- [Step 1: Install Python](#step-1-install-python)
- [Step 2: Download the timer](#step-2-download-the-timer)
- [Step 3: Open the timer](#step-3-open-the-timer)
- [Step 4: Get to know the window](#step-4-get-to-know-the-window)
- [Step 5: Add your first project](#step-5-add-your-first-project)
- [Step 6: Track your time](#step-6-track-your-time)
- [Step 7: Start with Windows (optional)](#step-7-start-with-windows-optional)
- [Renaming, archiving and restoring projects](#renaming-archiving-and-restoring-projects)
- [Stepping away: the automatic pause](#stepping-away-the-automatic-pause)
- [Safe saving and crash recovery](#safe-saving-and-crash-recovery)
- [Where is my data?](#where-is-my-data)
- [Good to know](#good-to-know)
- [Troubleshooting](#troubleshooting)
- [Uninstall](#uninstall)
- [Advanced: change the 5-minute limit](#advanced-change-the-5-minute-limit)

---

## What is Work Timer?

Work Timer is a small window that **always stays on top** of your other windows, so you can see your time at a glance.

What it does for you:

- **Tracks time per project.** Study, a client job, a side project, whatever you like.
- **Pause and resume** whenever you take a break.
- **Pauses by itself** if you walk away from the computer (after 5 minutes without touching the keyboard or mouse).
- **Saves automatically** every minute, so a crash or power cut doesn't wipe out your work.
- **Can start with Windows** so it is always ready (you choose).
- **Keeps your records in plain files** that you can open and read yourself.

What you need:

| You need | Details |
|---|---|
| A computer | Windows 10 or 11 is the main target. Mac and Linux work with a few limits (see [Good to know](#good-to-know)). |
| Python | A free program that runs the timer. [Step 1](#step-1-install-python) shows you how to install it. |
| About 5 minutes | You only do the setup once. |

---

## Quick start

Already have Python? Here is the whole thing in five lines:

1. Download the files and keep `timer.pyw`, `timer.ico` and `timer.png` **together in one folder**.
2. **Double-click `timer.pyw`.**
3. Click the **gear** (⚙) and add a project.
4. Pick the project in the dropdown and press **Start**.
5. Press **Stop** when you're done. Your time is saved.

New to this? Follow the steps below. Each one has a picture.

---

## Step 1: Install Python

Python is a free program. The timer is written in Python, so your computer needs it to run the timer. You only do this once.

> **Already have Python 3?** Then skip to [Step 2](#step-2-download-the-timer). To find out, press the **Windows key**, type `cmd` and press **Enter**. In the black window type `python --version` and press **Enter**. If you see something like `Python 3.12.1`, you have it.

**To install it:**

1. Open your web browser and go to **python.org/downloads**.
2. Choose the **Windows** download. Python's website currently recommends its **Python install manager**. Download it and double-click the file to install it. (You can also get it from the **Microsoft Store** by searching for *Python install manager*, published by the Python Software Foundation.)
3. When the installation finishes, press the **Windows key**, type `cmd` and press **Enter** to open the black window.
4. Type `python --version` and press **Enter**. The first time, Python may offer to download itself. If it asks, agree. When it's done you should see a line like `Python 3.12.1`.

> Python's installer changes now and then, so your screens may not match what's written here. If you end up with the older style of installer that has a box called **Add python.exe to PATH**, tick that box, then click **Install Now**.

**One last check (10 seconds).** In the same black window, type this and press **Enter**:

```text
python -c "import tkinter; print('The timer can run here')"
```

If you see `The timer can run here`, you're ready. Close the black window. If you see an error instead, see [Troubleshooting](#troubleshooting).

---

## Step 2: Download the timer

1. On this GitHub page, click the green **Code** button, then click **Download ZIP**.
2. Open your **Downloads** folder, right-click the ZIP file and choose **Extract All...**, then click **Extract**.
3. Inside the new folder you'll see these files:

   | File | What it is |
   |---|---|
   | `timer.pyw` | The timer itself. This is the one you open. |
   | `timer.ico` and `timer.png` | The little stopwatch icon. |
   | `README.md` and `images` | This guide. You can ignore them. |

4. **Move the folder somewhere you'll keep it**, for example `Documents\WorkTimer`.

> ⚠️ **Keep the files together in the same folder.** The timer saves your time records in a `data` folder that it creates next to `timer.pyw`. If you move the files later, move the whole folder, including `data`.

---

## Step 3: Open the timer

**Double-click `timer.pyw`.**

A small window appears in the **top-right corner** of your screen:

![The timer the first time you open it](images/02-first-open.png)

It says **Add a project in Settings** because you haven't added any projects yet. We'll do that in Step 5.

> 💡 **Nothing happened, or Windows asks how to open the file?** See [Troubleshooting](#troubleshooting).

You can drag the window anywhere you like by its title bar, like any other window. It stays on top of your other windows.

---

## Step 4: Get to know the window

Here are the parts of the window:

![The timer window with numbered parts](images/03-main-window.png)

| # | Part | What it does |
|---|---|---|
| **1** | **Status strip** | Tells you what the timer is doing. **Grey IDLE** = waiting. **Green RUNNING** = counting. **Yellow PAUSED** = on hold. |
| **2** | **Project list** | Choose the project you are working on. |
| **3** | **Time** | Shows a dash (**-**) until you choose a project. After that it shows the time as hours : minutes : seconds. |
| **4** | **Start button** | Greyed out until you choose a project. While you work it becomes **Pause** (and **Resume** when paused), and a **Stop** button appears next to it. |
| **5** | **Gear** (⚙) | Opens **Settings**, where you add projects and choose if the timer starts with Windows. |

> 💡 Your window may look a little different from these pictures. Windows uses its own fonts and colours, and your window also has a **title bar** across the top that says *Work Timer* (the pictures show only the inside). Everything works the same.

---

## Step 5: Add your first project

A **project** is just a name for the thing you're working on, such as "Website redesign" or "Study - Math".

1. Click the **gear** (⚙) in the top-right corner of the timer. The **Settings** window opens next to it.

   ![The Settings window with no projects yet](images/04-settings-empty.png)

2. Click the white box under **Projects** and **type a name** for your project.

   ![Typing a project name](images/05-type-name.png)

3. Click **Add** (or press **Enter**). Your project appears in the list below with a number.

4. Add as many projects as you like.

   ![A list of projects](images/06-project-list.png)

5. Click **Close** when you're done.

> 💡 **Good to know:** every project needs its own name. Two projects can't have the same name (capital letters don't make a difference, so "Math" and "math" count as the same name).

---

## Step 6: Track your time

### 6.1 Choose a project

Click the project list and pick what you're about to work on.

![The project list opened](images/10-dropdown-open.png)

The time changes from a dash to `00:00:00` and the **Start** button turns on:

![A project has been chosen and Start is ready](images/11-project-chosen.png)

> 💡 **Picked the wrong one?** Open the list again and choose **- Select the Project -** at the very top. That puts everything back to the start, and you can pick again.

### 6.2 Press Start

The strip turns **green** and says **RUNNING**. The time counts up. The project list is locked while you work, so you can't switch projects by accident.

![The timer running](images/12-running.png)

### 6.3 Take a break with Pause

Press **Pause** whenever you stop for a break. The strip turns **yellow** and the time stops counting.

![The timer paused](images/13-paused.png)

Press **Resume** when you're back.

### 6.4 Press Stop when you're finished

**Stop** saves your session and gets the timer ready for next time. You're back to **IDLE** with no project chosen.

![The timer after pressing Stop](images/15-after-stop.png)

Each time you start a new session, you choose the project again. This keeps your time from going to the wrong project by mistake.

> 💡 **Closing the window with the X button also saves your session.**

### The colours at a glance

| What you see | What it means |
|---|---|
| **IDLE** (grey) | Nothing is running. Choose a project to begin. |
| **RUNNING** (green) | The timer is counting your work time. |
| **PAUSED** (yellow) | You pressed Pause. The time is on hold. |
| **PAUSED (inactive)** (yellow) | The timer paused itself because you were away. See [the automatic pause](#stepping-away-the-automatic-pause). |

---

## Step 7: Start with Windows (optional)

If you'd like the timer to open by itself every time you turn on your computer:

1. Click the **gear** (⚙).
2. **Tick** the box **Start Work Timer when Windows starts**.

   ![The Start with Windows box ticked](images/09-start-with-windows.png)

3. Click **Close**.

That's all. Next time you sign in to Windows, the timer opens on its own. To turn it off again, open Settings and **untick** the box. You can do this any time.

> ⚠️ If you move or rename the timer folder later, open Settings, **untick** the box, and **tick it again**. That tells Windows the new place.
>
> The box is only available on Windows. On Mac or Linux it is greyed out.

---

## Renaming, archiving and restoring projects

Open **Settings** (the gear ⚙) to manage your projects.

**Rename a project**

1. Click **Edit** next to the project. Its name appears in the box at the top.
2. Change the name and click **Save** (or click **Cancel** to leave it as it was).

![Renaming a project](images/07-edit-project.png)

Your old records keep working. The timer remembers each project by its number, not by its name, so a rename is always safe. Records you saved *before* the rename keep the name they had at the time.

**Archive a project you don't need any more**

Click **Archive** next to it. The project disappears from the project list on the timer, so it's not in your way. It turns grey in Settings and says *(archived)*.

![An archived project](images/08-archived.png)

**Restore it**

Changed your mind? Click **Restore** and it's back in the list.

> 💡 **Why can't I delete a project?** On purpose. Your old time records belong to their project. Archiving hides a project without losing the history behind it.

---

## Stepping away: the automatic pause

Forgot to press Pause before lunch? No problem.

If the timer is **running** and you don't touch the keyboard or mouse for **5 minutes**, it pauses itself. The strip turns yellow and says **PAUSED (inactive)**:

![The timer paused itself because you were away](images/14-paused-inactive.png)

When you come back, press **Resume**. The timer doesn't restart on its own, because it can't know if you were really working.

Things to know:

- The first 5 minutes of quiet **still count** as work time (you might just have been reading).
- If your computer **goes to sleep for 5 minutes or longer** while the timer is running, it pauses when the computer wakes up, and the time it slept is **not counted**.
- Pauses you make with the button and pauses the timer makes by itself are **saved separately**, so you can see the difference later in your records.

---

## Safe saving and crash recovery

- The timer **saves your unfinished session every minute** in the background.
- If your computer crashes, loses power, or the timer is closed in a way that doesn't let it save, just **open the timer again**. Your session comes back, **paused** (yellow), with the project and the time it had. Then choose **Resume** to keep going or **Stop** to save it.
- You can lose up to about **one minute** of work in a crash. Everything before that is kept.
- Run **only one copy** of the timer at a time.

---

## Where is my data?

Everything is saved on **your computer**, in a folder called `data`, right next to `timer.pyw`. There's one small file per month:

```text
WorkTimer/
├── timer.pyw
├── timer.ico
├── timer.png
└── data/
    ├── projects.json        <- your list of projects
    └── 2026/
        ├── 11.json          <- November 2026
        └── 12.json          <- December 2026
```

Each stopped session is added to the file of the month it **started** in.

### Opening a file

Right-click a `.json` file, choose **Open with**, then **Notepad**. These are plain text files, so you can read them like any note.

A saved session looks like this:

```json
{
  "date": "2026-12-24",
  "project_id": 1,
  "project": "Website redesign",
  "start": "09:00:00",
  "end": "10:45:00",
  "duration": "01:30:00",
  "manual_pause": "00:05:00",
  "idle_pause": "00:10:00",
  "pauses": [
    { "type": "manual", "start": "09:40:00", "end": "09:45:00", "duration": "00:05:00" },
    { "type": "idle",   "start": "10:05:00", "end": "10:15:00", "duration": "00:10:00" }
  ]
}
```

### What each line means

| Line | Meaning |
|---|---|
| `date` | The day the session started. |
| `project` and `project_id` | The project, and the number the timer uses to remember it. |
| `start` and `end` | The clock times when the session started and finished. |
| `duration` | **The time you actually worked**, with the pauses taken out. |
| `manual_pause` | Total time you spent paused using the **Pause** button. |
| `idle_pause` | Total time the timer was paused because you were **away**. |
| `pauses` | A list of every single pause, with its start, end and length. |

**Why is `duration` shorter than `end` minus `start`?** Because of the pauses. In the example the session ran from 9:00 to 10:45 (1 hour 45 minutes). Take away 5 minutes of Pause and 10 minutes of being away, and you get 1 hour 30 minutes of real work.

### Back up your data

Copy the whole `data` folder to a safe place now and then (a USB stick or cloud storage). That's all you need to keep your history safe.

> 🔒 **Your data stays private.** The timer never uses the internet. If you put this project on GitHub yourself, the included `.gitignore` file keeps your `data` folder from being uploaded.

> 🚧 **Coming later:** a report screen to see your totals per project and per week. For now, your records are saved quietly in the background.

---

## Good to know

- **Keep the files together.** `timer.pyw`, `timer.ico`, `timer.png` and the `data` folder belong in the same folder.
- **Don't open two timers at once.**
- **You can only change the project while the timer is idle.** To switch tasks, press Stop, then choose the next project and press Start.
- **No project, no Start.** The Start button stays grey until you choose a project.
- **Mac and Linux:** the timer works there too, with these differences. The "Start with Windows" box is greyed out. The automatic pause is built for Windows, Mac, and Linux with the common X11 desktop; it isn't available on Linux with Wayland. If the automatic pause can't work on your computer, the window title says **Work Timer (no auto-pause)**.
- **Project status:** this is an early version. It was built and checked with automated tests on Linux. The parts that are specific to Windows and Mac (starting with Windows, the taskbar icon, noticing when you're away, and the Python setup in Step 1) are written for those systems but are still being confirmed on real computers. If something doesn't work for you, please open an *Issue* on this GitHub page and describe what happened.

---

## Troubleshooting

**I double-click `timer.pyw` and nothing happens.**
Most likely Python isn't installed yet, or isn't set up properly. Go back to [Step 1](#step-1-install-python) and run the two checks at the end of it. To see what the problem is:

1. Open the timer's folder in File Explorer.
2. Click the address bar at the top, type `cmd` and press **Enter**. A black window opens.
3. Type `python timer.pyw` and press **Enter**.
4. If there's a problem, a message appears in the black window. Take a picture of it if you need to ask for help.

(To open the timer from the black window without leaving the black window open, type `pythonw timer.pyw` instead.)

If the message mentions `tkinter`, your Python was installed without the part that draws windows. Install Python again with the steps in Step 1 and make sure you let it install everything.

**Windows asks "How do you want to open this file?" or opens it in Notepad.**
Right-click `timer.pyw`, choose **Open with** (or **Choose another app**), pick **Python**, tick **Always use this app**, and click **OK**.

**The Start button is grey.**
That's normal until you choose a project. Open the project list and pick one. If the list says **Add a project in Settings**, you haven't added a project yet. See [Step 5](#step-5-add-your-first-project).

**The timer paused by itself.**
You were away from the keyboard and mouse for 5 minutes. See [the automatic pause](#stepping-away-the-automatic-pause). Press **Resume**.

**I forgot to press Stop yesterday.**
Open the timer. If a session is waiting, you'll see it **paused**, with the project and the time it had. Press **Stop** to save it. The timer pauses itself when you leave, so the time you were away isn't counted as work.

**A message says "Could not save".**
The file for this month is probably open in another program, or it got damaged. Close any program that has it open, then press **Stop** again. Your time is still in the timer window until it's saved.

**A message says "Projects can't be changed because data/projects.json can't be read".**
The file with your project list is damaged, probably from editing it by hand. The timer stops you from changing it so it can't make things worse. Restore your backup copy of `data/projects.json`, or fix it, then open Settings again.

**The "Start Work Timer when Windows starts" box is greyed out.**
That box only works on Windows.

---

## Uninstall

1. Open **Settings** (the gear ⚙) and **untick** *Start Work Timer when Windows starts*, if you ticked it.
2. Close the timer.
3. **Copy the `data` folder somewhere safe** if you want to keep your records.
4. Delete the timer's folder.

Python can stay on your computer, or you can remove it in Windows **Settings > Apps**.

---

## Advanced: change the 5-minute limit

Comfortable with a text file? You can change how long the timer waits before pausing by itself.

1. Close the timer.
2. Right-click `timer.pyw`, choose **Open with**, then **Notepad**.
3. Near the top, find this line:

   ```python
   IDLE_LIMIT = 5 * 60  # pause after this many seconds without keyboard or mouse
   ```

4. Change the `5` to the number of minutes you want (for example `10`), then save the file.
5. Open the timer again.

If you break something, download the file again from GitHub and replace it. Your `data` folder isn't affected.
