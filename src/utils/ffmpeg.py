# src/utils/ffmpeg.py - Gestion de FFmpeg. 

import os
import sys
from pathlib import Path

import subprocess

def hide_subprocess_console():
    """Empêche l'ouverture d'une fenêtre console pour les sous-processus sous Windows."""
    if not sys.platform.startswith("win"):
        return

    original_popen = subprocess.Popen

    class NoConsolePopen(original_popen):
        def __init__(self, *args, **kwargs):
            creationflags = kwargs.get("creationflags", 0)
            kwargs["creationflags"] = creationflags | subprocess.CREATE_NO_WINDOW
            super().__init__(*args, **kwargs)

    subprocess.Popen = NoConsolePopen


def get_application_base_path():
    """
    Retourne le répertoire de base de l'application.

    Fonctionne à la fois :
    - en développement ;
    - avec un exécutable PyInstaller.
    """

    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parent.parent.parent


def get_ffmpeg_directory():
    """
    Retourne le répertoire contenant FFmpeg.
    """

    base_path = get_application_base_path()

    return base_path / "ffmpeg-bin"


def get_ffmpeg_path():
    """
    Retourne le chemin vers ffmpeg.exe s'il est fourni
    avec l'application.

    Retourne None si aucun exécutable local n'est trouvé.
    """
    
    ffmpeg_dir = get_ffmpeg_directory()

    if sys.platform.startswith("win"):
        ffmpeg_path = ffmpeg_dir / "ffmpeg.exe"
    else:
        ffmpeg_path = ffmpeg_dir / "ffmpeg"

    if ffmpeg_path.exists():
        return ffmpeg_path

    return None


def configure_ffmpeg():
    """
    Configure FFmpeg pour l'application.
    Privilégie la version locale, puis utilise celle du PATH.
    """

    ffmpeg_path = get_ffmpeg_path()

    if ffmpeg_path is not None:
        ffmpeg_dir = str(ffmpeg_path.parent)
        current_path = os.environ.get("PATH", "")

        if ffmpeg_dir not in current_path.split(os.pathsep):
            os.environ["PATH"] = (
                ffmpeg_dir + os.pathsep + current_path
            )

        # Configuration explicite de Pydub
        try:
            from pydub import AudioSegment
            AudioSegment.converter = str(ffmpeg_path)
        except ImportError:
            pass

        return str(ffmpeg_path)

    # Repli sur une installation globale
    from shutil import which

    system_ffmpeg = which("ffmpeg")

    if system_ffmpeg:
        try:
            from pydub import AudioSegment
            AudioSegment.converter = system_ffmpeg
        except ImportError:
            pass

        return system_ffmpeg

    raise FileNotFoundError(
        "FFmpeg est introuvable. Vérifiez le dossier ffmpeg-bin "
        "ou installez FFmpeg sur le système."
    )
