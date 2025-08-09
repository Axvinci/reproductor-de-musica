from yt_dlp import YoutubeDL

def descargar_audio(url):
    opciones = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        # Indicar la ruta completa al binario de FFmpeg
        'ffmpeg_location': 'C:/ffmpeg/ffmpeg-master-latest-win64-gpl/bin',
        'outtmpl': '%(title)s.%(ext)s',
    }

    with YoutubeDL(opciones) as ydl:
        ydl.download([url])

if __name__ == "__main__":
    url = input("Introduce la URL del video de YouTube: ")
    descargar_audio(url)
