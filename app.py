# app.py - Point d'entrée principal de l'application MediaTranscriber.

from src.utils.ffmpeg import configure_ffmpeg, hide_subprocess_console
from src.gui.application import MediaConverterApp

def main():
    hide_subprocess_console()
    configure_ffmpeg()

    application = MediaConverterApp()
    application.mainloop()

if __name__ == "__main__":
    main()



