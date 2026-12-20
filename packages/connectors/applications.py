"""Discover supported local application executables without launching them."""
import shutil

APPLICATIONS = {
    "word": ("WINWORD.EXE",), "excel": ("EXCEL.EXE",), "powerpoint": ("POWERPNT.EXE",),
    "vscode": ("code.cmd", "code.exe"), "matlab": ("matlab.exe",),
    "kicad": ("kicad.exe",), "vivado": ("vivado.bat",),
    "altium": ("X2.EXE",), "simulink": ("matlab.exe",),
    "git": ("git",), "ffmpeg": ("ffmpeg",), "aws": ("aws",),
}

def discover(which=shutil.which):
    return {name: next((path for executable in names if (path := which(executable))), None)
            for name, names in APPLICATIONS.items()}
