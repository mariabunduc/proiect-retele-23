import socket
import threading
import json

DISCOVERY_PORT = 5000
rooms = {"General": "224.1.1.1", "Tech": "224.1.1.2"}
clients = set()

def notify_all():
    msg = json.dumps({"action": "UPDATE", "rooms": rooms, "msg": "Lista actualizata"})
    for addr in clients:
        try:
            sock.sendto(msg.encode('utf-8'), addr)
        except:
            pass

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(('', DISCOVERY_PORT))

def listen_discovery():
    while True:
        data, addr = sock.recvfrom(1024)
        msg = json.loads(data.decode('utf-8'))
        if msg.get("action") == "DISCOVER":
            clients.add(addr)
            resp = json.dumps({"action": "ROOM_LIST", "rooms": rooms})
            sock.sendto(resp.encode('utf-8'), addr)

threading.Thread(target=listen_discovery, daemon=True).start()

print("Comenzi: add <nume> <ip>, del <nume>, list")
while True:
    cmd = input("Server> ").strip().split()
    if not cmd: continue
    
    if cmd[0] == "add" and len(cmd) == 3:
        rooms[cmd[1]] = cmd[2]
        notify_all()
        print(f"Camera {cmd[1]} adaugata.")
        
    elif cmd[0] == "del" and len(cmd) == 2:
        if cmd[1] in rooms:
            del rooms[cmd[1]]
            notify_all()
            print(f"Camera {cmd[1]} stearsa.")
        else:
            print("Camera nu exista.")
            
    elif cmd[0] == "list":
        print(rooms)
