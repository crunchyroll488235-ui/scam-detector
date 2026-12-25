# Setting up your computer

Not tested on Windows or macOS yet. Tell me which system you use and what happens.

## What you need

| Tool | Used for | When |
|---|---|---|
| Python 3.13 | Machine learning | Now |
| Git | Saving versions | Now |
| Visual Studio Code, with its Python and Jupyter extensions | Editing and notebooks | Now |
| Android Studio (includes the JDK, Android SDK and emulator) | The app | Before Phase 5 |

## 1. Install the tools

**Windows** (in PowerShell):

```powershell
winget install Python.Python.3.13
winget install Git.Git
winget install Microsoft.VisualStudioCode
winget install Google.AndroidStudio
```

**macOS or Linux:** download from the official sites: https://www.python.org/downloads/, https://git-scm.com/downloads, https://code.visualstudio.com and https://developer.android.com/studio.

## 2. Set up the project

Open a terminal in the `scam-detector` folder.

**Windows:**

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

If PowerShell refuses to run the activate script, run this once in the same window and try again:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

**macOS or Linux:**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
```

The last line of the output should say `passed`, with no failures.

## 3. Set up Android Studio (before Phase 5)

1. Open Android Studio and accept the standard setup. It downloads the Android SDK.
2. For an emulator: **Tools > Device Manager > Create device**, then choose a phone.
3. For your own phone: in **Settings > About phone**, tap **Build number** seven times. Then turn on **USB debugging** in **Developer options** and connect the cable.

## 4. Run the app

1. Update Android Studio to the newest version.
2. Choose **Open** and pick the `android` folder, not the whole project. The first sync downloads libraries and takes a while.
3. Choose your phone or emulator at the top, then press **Run**.
4. Go through `docs/app_test_sheet.md`.

If Android says "App not installed", remove the older test app first. An APK file sent to you and an app run from Android Studio are signed differently, so one cannot replace the other. Removing the app deletes its history.
