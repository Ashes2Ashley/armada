# Easy deployment

## WSL2: one command

From the cloned repository inside WSL2:

```bash
cd beacon-hunt-kit
chmod +x install_wsl2.sh
./install_wsl2.sh --yes
```

The installer:

1. Installs Python 3 and Tkinter through `apt` if missing.
2. Copies the application to `~/.local/share/armada-beacon-hunt`.
3. Creates the `armada-beacon-hunt` command in `~/.local/bin`.
4. Adds the local bin directory to future shell sessions.
5. Keeps the source tree and generated reports separate.

Launch with:

```bash
armada-beacon-hunt
```

WSLg is recommended. If the GUI cannot open, use the Windows installer and browse to WSL files through `\\wsl$\Ubuntu\...`.

## Windows: double-click

Double-click:

```text
install_windows.bat
```

Or open PowerShell in this folder and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_windows.ps1
```

The installer:

1. Finds Python 3 and Tkinter.
2. Optionally installs Python through `winget` if Python is missing.
3. Copies the app to `%LOCALAPPDATA%\Armada\BeaconHunt`.
4. Creates Desktop and Start Menu shortcuts.
5. Can be rerun safely to update the installation.

Advanced options:

```powershell
.\install_windows.ps1 -NoShortcut
.\install_windows.ps1 -NoPythonInstall
```

## Safety and privacy

The application never executes scripts, binaries, PDFs, or embedded content and makes no network connections. It writes raw token/PII values to the separate token reports because this is intended for private personal-file recovery. Keep generated output folders private.
