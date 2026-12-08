# One-click GUI: Windows and WSL

## Windows

Install Python 3 with PATH enabled and Tkinter included, then double-click:

```text
run_windows.bat
```

PowerShell users can run `run_windows.ps1`. In the GUI, select normal Windows paths such as `C:\Evidence` or UNC paths exposed by WSL such as `\\wsl$\Ubuntu\home\user\evidence`.

## WSL

For Ubuntu/Debian WSL, install the standard-library GUI dependency once:

```bash
sudo apt update
sudo apt install -y python3 python3-tk
```

Then run:

```bash
chmod +x run_wsl.sh
./run_wsl.sh
```

With WSLg, the Tkinter window opens directly. Without WSLg, run the Windows launcher and browse to `\\wsl$\<Distro>\...`, or use the WSL path `/mnt/c/...` from the WSL launcher.

## What the GUI does

1. Choose a Windows or WSL-accessible input file/folder.
2. Choose an output folder.
3. Optionally select **Parse all regular files**.
4. Run the read-only parse.
5. Review `files.jsonl`, `files.csv`, `tokens.jsonl`, `tokens.csv`, and `summary.json`. Raw token/PII values are included automatically in the two token reports for personal-file recovery, so keep the output folder private.

The parser never executes `.exe`, `.dll`, `.js`, shell scripts, PDFs, or other input files. It does not contact the network or modify the input tree. Token outputs contain raw values, hashes, masked previews, and safe JWT metadata; treat them as private recovery artifacts.

## Path examples

| Environment | Example |
|---|---|
| Windows | `C:\\Users\\Alice\\Evidence` |
| WSL reading Windows | `/mnt/c/Users/Alice/Evidence` |
| Windows reading WSL | `\\\\wsl$\\Ubuntu\\home\\alice\\evidence` |
| WSL home | `/home/alice/evidence` |
