import socket
import threading
import json
import struct

DISCOVERY_PORT = 5000
CHAT_PORT = 5007

class ChatClient:
    def __init__(self, username):
        self.username = username
        self.rooms = {}
        self.current_room = None
        self.chat_sock = None
        self.sys_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        threading.Thread(target=self.listen_updates, daemon=True).start()

    def listen_updates(self):
        while True:
            data, _ = self.sys_sock.recvfrom(1024)
            msg = json.loads(data.decode('utf-8'))
            if msg.get("action") in ["ROOM_LIST", "UPDATE"]:
                self.rooms = msg.get("rooms", {})

                if self.current_room and self.current_room not in self.rooms:
                    deleted_room = self.current_room
                    print(f"\nEroare: Camera '{deleted_room}' a fost stearsa!")
                    self.leave_room()

                print(f"\nMesaj server: {msg.get('msg', 'Lista actualizata')}: {list(self.rooms.keys())}")
                print(f"({self.current_room or 'Lobby'})> ", end="", flush=True)

    def discover_rooms(self):
        msg = json.dumps({"action": "DISCOVER"})
        self.sys_sock.sendto(msg.encode('utf-8'), ('127.0.0.1', DISCOVERY_PORT))

    def leave_room(self):
        if self.chat_sock:
            try:
                room_ip = self.rooms.get(self.current_room)
                if room_ip:
                    mreq = struct.pack('4s4s', socket.inet_aton(room_ip), socket.inet_aton('127.0.0.1'))
                    self.chat_sock.setsockopt(socket.IPPROTO_IP, socket.IP_DROP_MEMBERSHIP, mreq)
                self.chat_sock.close()
            except:
                pass
            self.chat_sock = None
            self.current_room = None

    def join_room(self, room_name):
        if room_name not in self.rooms: 
            print("Eroare: Camera nu exista.")
            return
        self.leave_room()
        self.current_room = room_name
        self.chat_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.chat_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.chat_sock.bind(('', CHAT_PORT))
        self.chat_sock.settimeout(0.5)
        self.chat_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)
        self.chat_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton('127.0.0.1'))
        mreq = struct.pack('4s4s', socket.inet_aton(self.rooms[room_name]), socket.inet_aton('127.0.0.1'))
        self.chat_sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        threading.Thread(target=self.listen_chat, args=(self.chat_sock,), daemon=True).start()
        print(f"Mutat in: {room_name}")

    def listen_chat(self, sock_ref):
        while self.chat_sock == sock_ref:
            try:
                data, _ = sock_ref.recvfrom(1024)
                msg = json.loads(data.decode('utf-8'))
                if self.chat_sock == sock_ref and msg.get("room") == self.current_room and msg.get("user") != self.username:
                    print(f"\n[{msg['room']}] {msg['user']}: {msg['text']}")
                    print(f"({self.current_room})> ", end="", flush=True)
            except socket.timeout:
                continue
            except: break

    def run(self):
        print("Bine ai venit!")
        print("Comenzi: /list, /join <nume_camera>, /leave")
        self.discover_rooms()
        while True:
            cmd = input(f"({self.current_room or 'Lobby'})> ").strip()
            if cmd == "/list":
                self.discover_rooms()
            elif cmd.startswith("/join "):
                self.join_room(cmd.split()[1])
            elif cmd == "/leave":
                if self.current_room:
                    self.leave_room()
                    print("Ai parasit camera. Esti in Lobby.")
                else:
                    print("Nu esti in nicio camera.")
            elif not cmd.startswith("/"):
                # Validare pentru mesaj gol: nu trimitem pachete multicast fara continut.
                if not cmd.strip():
                    print("Mesajul nu poate fi gol.")
                    continue

                if self.chat_sock and self.current_room in self.rooms:
                    msg = json.dumps({"user": self.username, "text": cmd, "room": self.current_room})
                    self.chat_sock.sendto(msg.encode('utf-8'), (self.rooms[self.current_room], CHAT_PORT))
                else:
                    if self.current_room and self.current_room not in self.rooms:
                        print(f"Eroare: Camera '{self.current_room}' a fost stearsa!")
                        self.leave_room()
                    else:
                        print("Nu esti in nicio camera.")

if __name__ == "__main__":
    client = ChatClient(input("User: "))
    client.run()
