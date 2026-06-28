# Python klient til musikstreaming-workshop
# Instruktioner:
# I dette Python-script mangler der noget kode før klienten er klar til brug...
# Alle steder hvor der mangler kode, står der et hint du kan bruge til at komme igang.
# Vær ikke bange for at bede om hjælp :)

# Hvis du bliver færdig er her nogle ekstraopgaver:
# [ ] Funktion til at pause, stoppe og gå til næste sang
# [ ] Se playliste-opgave i server-koden
# [ ] Se kompression-opgave i server-koden

import audioio as aio
import time
from socket import *

# Konfiguration:
server_name = 'localhost'
server_port = 12000


class PauseableAudio:
    def __init__(self, filename):
        self.data, self.rate = aio.load_audio(filename)
        self.player = aio.PlayAudio()

        self.start_time = None
        self.pause_position = 0  # sample index
        self.playing = False

    def play(self):
        self.start_time = time.time()
        self.player.play(self.data[self.pause_position:], self.rate, blocking=False)
        self.playing = True

    def pause(self):
        if self.playing:
            elapsed = time.time() - self.start_time
            self.pause_position += int(elapsed * self.rate)
            self.player.stop()
            self.playing = False

    def resume(self):
        if not self.playing:
            self.play()

    def stop(self):
        self.player.stop()
        self.pause_position = 0
        self.playing = False


# Main loop:
running = True
cameFromSkip = False
while running:
    if not cameFromSkip:
        message = input("Klar til næste handling\n")# Hint: https://en.wikibooks.org/wiki/Non-Programmer%27s_Tutorial_for_Python_3/Who_Goes_There%3F
    
    cameFromSkip = False

    if message == "exit":
        print("Lukker applikation")
        running = False
        continue

    # Skab en socket der bruger TCP: 
    client_socket = socket(AF_INET, SOCK_STREAM)

    # Forbind til serveren:
    client_socket.connect((server_name, server_port)) # Hint: https://docs.python.org/3.12/library/socket.html#example (se eksempel nr 2)

    # Send beskeden til serveren:
    client_socket.sendto(bytes(message,"utf-8"),(server_name, server_port))

    # Vent på svar fra serveren:
    print("Venter på svar fra serveren")
    response, server_address = client_socket.recvfrom(2048)

    # Foretag en handling ud fra svaret:
    if message == "list_songs":
        # List alle sange
        print("Alle sange:")
        print(response.decode())
    else: 
        # Tjek om serveren har sendt en fejlbesked:
        try:
            # Hint: Her mangler en if-sætning...
            if response.decode() == "bib bob":
                print("Ukendt kommando")
                continue
        except UnicodeDecodeError:
            pass

        # Modtag sangen (lidt af gangen) og afspil:
        acc_message = response
        while len(response) > 0:
            acc_message = acc_message + response 
            response, server_address = client_socket.recvfrom(65000)

    
        # Skriv sangen til en fil på disk:
        with open("cache/current_song.wav", "w+b") as file:
            print("Skriver musik til fil...")
            file.write(acc_message) # Der mangler en funktion lige inden "(acc_message)". Hint: https://en.wikibooks.org/wiki/Non-Programmer%27s_Tutorial_for_Python_3/File_IO

        # Afspil sangen:
        print("Afspiller sangen...")
        # Hent sangen fra disk her. Hint: https://pypi.org/project/audioio/
        audio = PauseableAudio("cache/current_song.wav")
        audio.play()

        while True:
            command = input("pause/resume/stop/skip\n")

            if command == "pause":
                audio.pause()
            elif command == "resume":
                audio.resume()
            elif command == "stop":
                audio.stop()
                break
            elif command == "skip":
                audio.stop()

                client_socket.close()

                # Ask server for song list using a new connection
                client_socket = socket(AF_INET, SOCK_STREAM)
                client_socket.connect((server_name, server_port))
                client_socket.sendall("list_songs".encode("utf-8"))

                response = client_socket.recv(2048)
                songs = response.decode().splitlines()

                songs = [song for song in songs if song != message]

                if songs:
                    message = songs[0]
                    cameFromSkip = True

                break

    # Luk forbindelsen:
    client_socket.close()

