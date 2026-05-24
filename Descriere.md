# Chat cu Camere Virtuale (Proiect Rețele de Calculatoare)

Acest proiect reprezintă o aplicație distribuită de tip client-server care permite comunicarea în timp real între utilizatori, organizați pe camere virtuale. Sistemul utilizează protocoalele UDP pentru a asigura o latență scăzută, gestionând dinamic grupurile de chat prin tehnologii multicast.

## Funcționalități Principale

- **Server de Gestionare (Discovery & Updates)**: Coordonează lista camerelor virtuale, menține evidența clienților activi și notifică automat toți utilizatorii la orice modificare a structurii camerelor (adaugă/șterge).
- **Comunicare Multicast**: Utilizarea adreselor de Clasa D pentru a izola fluxurile de mesaje pe camere specifice, asigurând că un client primește doar mesajele destinate camerei în care este activ.
- **Protocol de Descoperire (Broadcast)**: Clienții interoghează automat serverul la pornire pentru a prelua lista actualizată a camerelor disponibile și adresele acestora.
- **Robustete și Validări**: Sistemul tratează grațios situațiile de eroare (camera ștearsă în timp ce utilizatorul era activ, mesaje goale, join în camere inexistente).

## Structura Arhitecturală a Proiectului

- `server.py` - Inima sistemului; gestionează starea camerelor și coordonează broadcast-ul de actualizare.
- `client.py` - Interfața utilizatorului; se ocupă de abonarea la grupurile multicast și redarea mesajelor primite.
- `Dockerfile` & `docker-compose.yml` - Fișierele de configurare pentru containerizarea serverului, facilitând o implementare rapidă și izolată.

## Scenarii de Utilizare

### 1. Administrarea în Timp Real (Consola Serverului)

Dacă dorești să gestionezi camerele în timp ce aplicația rulează, poți folosi terminalul unde este pornit serverul:

1. Tastează `list` pentru a vedea configurația actuală.
2. Folosește `add <nume> <ip>` (ex: `add Sport 224.1.1.5`) pentru a crea o cameră nouă.
3. Imediat, toți clienții vor primi o notificare de actualizare și vor putea vedea noua cameră în listă.

### 2. Izolare prin Multicast

Sistemul asigură o izolare logică completă:

1. Conectează doi clienți la camera "General".
2. Conectează un al treilea client la camera "Tech".
3. Mesajele trimise de cei din "General" nu vor ajunge niciodată la clientul din "Tech", demonstrând funcționarea corectă a filtrelor multicast.

### 3. Rezistență la Erori (Robustete)

Sistemul este proiectat pentru a menține integritatea operațională în condiții de modificare dinamică a topologiei rețelei:

1. **Sincronizare și Detecție**: În cazul ștergerii unei camere active, clientul recepționează imediat mesajul de tip `UPDATE` (broadcast) transmis de server.
2. **Auto-curățare (Fail-safe)**: Aplicația detectează eliminarea resursei din lista locală, declanșează automat procedura de părăsire a camerei și notifică utilizatorul, prevenind trimiterea de pachete către adrese multicast invalide.
3. **Validare Proactivă**: Orice tentativă de comunicare este prefațată de o verificare a existenței camerei în dicționarul local, eliminând riscul de crash sau blocaj la nivelul stivei UDP.

---
