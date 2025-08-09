import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import random
import time
import keyboard
import pygame

CROSSFADE_TIME = 3.0
SKIP_FADEOUT_TIME = 1000
CHECK_INTERVAL = 0.1

class MusicPlayer:
    def __init__(self):
        self.en_pausa = False
        self.next_requested = False
        self.prev_requested = False
        self.archivos = []
        self.indice_actual = 0
        
        pygame.mixer.init()
        self.channel0 = pygame.mixer.Channel(0)
        self.channel1 = pygame.mixer.Channel(1)
        self.channel0.set_volume(1.0)
        self.channel1.set_volume(1.0)
        
        # Cambiamos las teclas a ctrl+right y ctrl+left
        keyboard.add_hotkey('ctrl+space', self.on_pause)
        keyboard.add_hotkey('ctrl+right', self.on_next)
        keyboard.add_hotkey('ctrl+left', self.on_prev)

    def on_pause(self):
        self.en_pausa = not self.en_pausa
        if self.en_pausa:
            self.channel0.pause()
            self.channel1.pause()
            print("Reproducción pausada.")
        else:
            self.channel0.unpause()
            self.channel1.unpause()
            print("Reproducción reanudada.")

    def on_next(self):
        self.next_requested = True
        print("Saltando a la siguiente canción...")

    def on_prev(self):
        self.prev_requested = True
        print("Retrocediendo a la canción anterior...")

    def obtener_archivos_mp3(self, carpeta):
        try:
            archivos_locales = [f for f in os.listdir(carpeta) if f.lower().endswith('.mp3')]
            if not archivos_locales:
                print("No se encontraron archivos .mp3 en la carpeta seleccionada.")
                return []
            return [os.path.join(carpeta, f) for f in archivos_locales]
        except FileNotFoundError:
            print("La carpeta no existe. Verifica la ruta e inténtalo de nuevo.")
            return []

    def cargar_sonido(self, ruta):
        try:
            return pygame.mixer.Sound(ruta)
        except pygame.error as e:
            print(f"Error al cargar {ruta}: {e}")
            return None

    def reproducir(self, carpeta, repeticiones):
        self.archivos = self.obtener_archivos_mp3(carpeta)
        if not self.archivos:
            return

        infinito = (repeticiones == 8)
        if infinito:
            print("\nModo infinito ACTIVADO.")

        random.shuffle(self.archivos)
        total_pistas_reproducidas = 0

        try:
            while True:
                if not infinito and total_pistas_reproducidas >= repeticiones:
                    break

                if self.next_requested:
                    self.indice_actual += 1
                    if self.indice_actual >= len(self.archivos):
                        random.shuffle(self.archivos)
                        self.indice_actual = 0
                    self.next_requested = False
                    self.channel0.stop()
                    continue

                if self.prev_requested:
                    self.indice_actual -= 1
                    if self.indice_actual < 0:
                        random.shuffle(self.archivos)
                        self.indice_actual = len(self.archivos) - 1
                    self.prev_requested = False
                    self.channel0.stop()
                    continue

                if self.indice_actual >= len(self.archivos):
                    random.shuffle(self.archivos)
                    self.indice_actual = 0

                pista_actual = self.archivos[self.indice_actual]
                sound_actual = self.cargar_sonido(pista_actual)

                if not sound_actual:
                    self.indice_actual += 1
                    continue

                print(f"\nReproduciendo: {os.path.basename(pista_actual)}")
                self.channel0.play(sound_actual)

                while self.channel0.get_busy():
                    if self.next_requested or self.prev_requested:
                        self.channel0.stop()
                        break
                    time.sleep(CHECK_INTERVAL)

                if not (self.next_requested or self.prev_requested):
                    total_pistas_reproducidas += 1
                    self.indice_actual += 1

        except KeyboardInterrupt:
            print("\nInterrupción manual detectada. Cerrando reproductor...")
        finally:
            print("\nReproducción finalizada.")
            pygame.mixer.quit()
            keyboard.unhook_all_hotkeys()
            pygame.quit()

if __name__ == "__main__":
    carpeta = input("Introduce la ruta de la carpeta que contiene los archivos .mp3: ").strip()
    rep = input("¿Cuántos sonidos aleatorios deseas reproducir? ")

    try:
        repeticiones = int(rep)
    except ValueError:
        repeticiones = 1

    player = MusicPlayer()
    player.reproducir(carpeta, repeticiones)