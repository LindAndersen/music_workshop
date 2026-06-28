# Python server til musikstreaming-workshop

# Ekstraopgaver:
# [ ] Hent automatisk listen over alle sange fra mappen med wav-filerne
# [ ] Lad brugeren lave en playliste med deres favorit-sange
# [ ] Komprimer filerne for mere effektiv transmission: https://digitalsoundandmusic.com/5-3-8-algorithms-for-audio-companding-and-compression/
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
import soundfile as sf
import os

server_port = 12000

# Skab en socket der bruger TCP:
server_socket = socket(AF_INET, SOCK_STREAM)
server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

# "Bind" socketen til localhost:12000
server_socket.bind(('', server_port))
server_socket.listen(1) # Forbind til max 1 klient af gangen
print ('Serveren er klar til at modtage anmodninger')

# Liste med alle sange:
#songs = ["slowlife", "onrepeat"]
songs = []
for filename in os.listdir("music"):
    if filename.endswith(".wav"):
        songs.append(os.path.splitext(filename)[0])
all_songs = '\n'.join(songs)
# Byg en String med alle sangene her. Hint: Brug et for-loop og sæt titlerne sammen med '+'

try:
    # Main loop:
    while True:
        # Vent på forbindelse fra en klient:
        connection, client_address = server_socket.accept()
        print("Forbundet til:", str(client_address))

        # Modtag besked:
        message = connection.recv(1024)

        # Foretag en handling ud fra beskeden:
        if message.decode() == "list_songs":
            print("Listing songs")
            
            # Her mangler en linje der sender listen over alle sangene. Hint: brug send() funktionen på 'connection'
            connection.send(all_songs.encode())
        elif message.decode() in songs:
            print("Afspiller" + message.decode()) 

            # Load fil:
            with open("music/" + message.decode() + ".wav", "r+b") as file:
                music_data = file.read() # Her mangler en funktion efter punktummet. Hint: https://en.wikibooks.org/wiki/Non-Programmer%27s_Tutorial_for_Python_3/File_IO

                # Send musik-data:
                total_sent = 0
                while total_sent < len(music_data):
                    sent = connection.send(music_data[total_sent:total_sent + 65000])
                    total_sent = total_sent + sent
                    print(f"Data sent: {sent}")
                    # Hint: Brug print() til at se hvor meget data der sendes for hver iteration af while-loopet


        else: # Hvis beskeden fra klienten ikke indeholdte en kendt sang eller kommando
            print("Ukendt kommando")

            error_msg = "bib bob" # Aftal den rigtige fejl-besked med din makker der laver serveren.
            connection.send(error_msg.encode())

        print("Lukker forbindelse til klienten")
        connection.close()
except KeyboardInterrupt:
    print("\nServer stopped by user.")

finally:
    server_socket.close()
    print("Server socket closed.")


## Music attributions:
# File: slowlife.mp3
# Royalty Free Music: https://www.bensound.com
# License code: OOZZL4BEAVPUMAHL
# Artist: : Benjamin Lazzarus

# File: onrepeat.mp3
# Music by https://www.bensound.com
# License code: BCZDPVV4NGTKJQAC
# Artist: : Marcus P.
