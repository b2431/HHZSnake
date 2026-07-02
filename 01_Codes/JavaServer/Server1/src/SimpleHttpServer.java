import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.HashMap;
import java.util.Map;

public class SimpleHttpServer 
{
    private final HttpServer server;//Instanz des HttpServers
    private static final String DB_URL = "jdbc:sqlite:leaderboard.db";//URL der SQLite-Datenbank

    public SimpleHttpServer(int port) throws IOException
    {
        server = HttpServer.create(new InetSocketAddress(port), 10);//startet den Server auf port, max. 10 wartende Verbindungen
        server.createContext("/submit-score", new SubmitScoreHandler());//Registriert Endpunkte für verschiedene Pfade und Handler-Klassen
        server.createContext("/scoreboard", new ScoreBoardHandler());
        server.createContext("/admin", new AdminHandler());
        server.createContext("/admin-action", new AdminActionHandler());
        server.setExecutor(null);// Verwende den Default Executor des HttpServers.Das bedeutet, dass ein interner Threadpool verwendet wird, der automatisch vom Server verwaltet wird
        initDatabase();
    }

    private void initDatabase() {
        try (Connection conn = DriverManager.getConnection(DB_URL);
             Statement statement = conn.createStatement()) {//verbindet sich mit DB und erstellt ein Statement-Objekt, um SQL-Befehle auszuführen
            statement.execute("CREATE TABLE IF NOT EXISTS leaderboard (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, points INTEGER NOT NULL)");//Erstellt die Tabelle "leaderboard" mit den Spalten id, name und points, falls sie nicht existiert
        } catch (SQLException exc) {
            exc.printStackTrace();// Gibt Fehlermeldung aus, falls ein Fehler auftritt
        }
    }

    public void start() 
    {
        server.start();
        System.out.println("Server gestartet auf http://0.0.0.0:" + server.getAddress().getPort());
    }

    public void stop(int delaySeconds) 
    {
        server.stop(delaySeconds);//Stoppt den Server nach einer Verzögerung (in Sekunden).
        System.out.println("Server gestoppt.");//Delay damit laufende Verbindungen noch abgeschlossen werden können
    }

    //Zeile 46 bis 57 von ChatGPT
    private boolean isAuthenticated(HttpExchange ex) {//Prüft die HTTP Basic Authentifizierung
        String auth = ex.getRequestHeaders().getFirst("Authorization");//liest Authorization-Header Feld
        if (auth == null || !auth.startsWith("Basic ")) return false;//prüft ob Header Feld existiert und ob es mit Basic beginnt

        String base64Credentials = auth.substring("Basic ".length());//Entfernt den Basicteil aus dem Header und behält nur den Base64-kodierten Teil übrig
        String credentials = new String(java.util.Base64.getDecoder().decode(base64Credentials), StandardCharsets.UTF_8);//dekodiert zu Klartext String
        String[] parts = credentials.split(":", 2);// teilt Benutzername und Passwort durch : auf
        if (parts.length != 2) return false;//wenn kein gültiges Format vorliegt, wird false zurückgegeben

        String username = parts[0];//Zuweisung von Benutzername und Passwort in eigene Variablen
        String password = parts[1];

        return "Gruppe6".equals(username) && "StarWars42".equals(password);//Vergleich mit Zugangsdaten. Ja ist im Klartext gespeichert:)
    }

    private class SubmitScoreHandler implements HttpHandler
    {
        @Override
        public void handle(HttpExchange exchange) throws IOException 
        {
            if (!exchange.getRequestMethod().equalsIgnoreCase("POST"))//wird bei /submit-score aufgerufen nimmt nur POST-Anfragen an.
            {
                exchange.sendResponseHeaders(405, -1);
                return;
            }
            //exchange zu String formatieren (Format "name=jonas&points=100")
            String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);

            String name = null;
            int points = 0;
            //Zeile 77-111von ChatGPT
            try  
            {
                //Info die im body Sting vorhanden ist unter benutzbaren variablen speichern
                for (String param : body.split("&")) 
                {
                    String[] parts = param.split("=");// Paar an "=" trennen → ["name", "jonas"]
                    String key = parts[0];
                    String value = URLDecoder.decode(parts[1], StandardCharsets.UTF_8);// URL-dekodieren
                    // Zuweisung an Variablen basierend auf dem Schlüssel
                    if (key.equals("name")) 
                    {
                        name = value;
                    } 
                    else if (key.equals("points")) 
                    {
                        points = Integer.parseInt(value);
                    }
                }
                //auf falsche Eingaben prüfen
                if (name == null || name.isEmpty() || points < 0) 
                {
                    throw new IllegalArgumentException("Ungültige Eingaben");
                }

                //Kommunikation zur Datenbank
                try (Connection conn = DriverManager.getConnection(DB_URL)) {
                    //nach existierendem Eintrag unter selbem Namen prüfen und Punkte des Eintrags zum Vergleichen speichern 
                    int savedPoints = -1;
                    try (PreparedStatement checkStmt = conn.prepareStatement("SELECT points FROM leaderboard WHERE name = ?")){
                        checkStmt.setString(1, name); //im Statement oben ? bei name = ? durch zu vergleichenden Namen ersetzen
                        try (ResultSet rs = checkStmt.executeQuery()) {
                            if (rs.next()) {
                                savedPoints = rs.getInt("points");// Punkte aus DB lesen
                            }
                        }
                    }
                    if (savedPoints != -1){ 
                        //Eintrag unter dem gleichen Namen existiert in Datenbank
                        if (points > savedPoints){
                            //update wenn neue Punktzahl größer als existierende
                            try (PreparedStatement updateStmt = conn.prepareStatement("UPDATE leaderboard SET points = ? WHERE name = ?")) {
                                updateStmt.setInt(1, points);
                                updateStmt.setString(2, name);
                                updateStmt.executeUpdate();
                            }
                        }
                    }
                    else{
                        //neuer Name ohne Eintrag
                        try (PreparedStatement insertStmt = conn.prepareStatement("INSERT INTO leaderboard (name, points) VALUES (?, ?)")) {
                            insertStmt.setString(1, name);
                            insertStmt.setInt(2, points);
                            insertStmt.executeUpdate();
                        }
                    }

                }
                catch (SQLException e){
                    e.printStackTrace();// Fehler bei DB-Operationen ausgeben
                }
                
                String message = "Score gespeichert!";
                exchange.sendResponseHeaders(200, message.length());// 200 OK + Länge des Inhalts
                try (OutputStream os = exchange.getResponseBody()) {
                    os.write(message.getBytes());// Antwort an den Client senden
                }
            }
            catch (Exception exc)
            {
                String message = "Fehlerhafte Eingabe";// Fehlerhafte Anfrage oder Parsingfehler → 400 Bad Request
                exchange.sendResponseHeaders(400, message.length());
                try (OutputStream os = exchange.getResponseBody()) 
                {
                    os.write(message.getBytes());
                }
            }
        }
    }

    private class ScoreBoardHandler implements HttpHandler{
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!exchange.getRequestMethod().equalsIgnoreCase("GET"))//wird bei /scoreboard aufgerufen nimmt nur GET-Anfragen an.
            {
                exchange.sendResponseHeaders(405, -1);//ansonsten 405 Method Not Allowed zurückgeben
                return;
            }
            // StringBuilder für die Antwort vorbereiten
            // Jede Zeile wird wie folgt aufgebaut: "name:points\n"
            StringBuilder responseBuilder = new StringBuilder();
            try (Connection conn = DriverManager.getConnection(DB_URL);//Verbindung zur DB
                 Statement stmt = conn.createStatement();
                 ResultSet rs = stmt.executeQuery("SELECT name, points FROM leaderboard ORDER BY points DESC")) { // Query ausführen, alle Einträge sortiert nach Punkten (absteigend)
                while (rs.next()) {
                    responseBuilder.append(rs.getString("name"))//Spielername
                                   .append(":")//Trennzeichen
                                   .append(rs.getInt("points"))//Punktzahl
                                   .append("\n");//Neue Zeile
                }
            } catch (SQLException e) {
                e.printStackTrace();
            }
            byte[] responseBytes = responseBuilder.toString().getBytes(StandardCharsets.UTF_8);// Antwort als Byte-Array kodieren (UTF-8)
            exchange.sendResponseHeaders(200, responseBytes.length);// HTTP-Antwort senden (200 OK + Länge der Antwort)
            try (OutputStream os = exchange.getResponseBody()) {// Antwortinhalt Scoreboard an den Client schicken
                os.write(responseBytes);//Antwort schreiben
            }

        }
    }

    private class AdminHandler implements HttpHandler {
        public void handle(HttpExchange ex) throws IOException {//Authentifizierung prüfen
            if (!isAuthenticated(ex)) {
                Headers headers = ex.getResponseHeaders();//holt Http Antwort Header
                headers.set("WWW-Authenticate", "Basic realm=\"Admin Bereich\"");// Browser zeigt Login-Feld
                ex.sendResponseHeaders(401, -1);// 401 Unauthorized
                ex.close();
                return;
            }
            StringBuilder html = new StringBuilder("<html><body><h2>Admin Panel</h2>");
            html.append("<form method='post' action='/admin-action'><button name='action' value='reset'>Rangliste zuruecksetzen</button></form><br>");
            html.append("<table border='1'><tr><th>ID</th><th>Name</th><th>Punkte</th><th>Aktion</th></tr>");

            try (Connection c = DriverManager.getConnection(DB_URL);
                 Statement s = c.createStatement();
                 ResultSet rs = s.executeQuery("SELECT id, name, points FROM leaderboard ORDER BY points DESC")) {
                while (rs.next()) {//Iteriere durch alle Ergebnisse (Spieler-Einträge)
                    int id = rs.getInt("id");
                    String name = rs.getString("name");//Lese ID, Name und Punkte des aktuellen Eintrags aus der Datenbank
                    int points = rs.getInt("points");
                    //Zeilen 210-222 von chat gpt
                    html.append("<tr><td>").append(id).append("</td><td>").append(name).append("</td><td>").append(points).append("</td><td>");
                    html.append("<form method='post' action='/admin-action' style='display:inline;'>")
                        .append("<input type='hidden' name='action' value='delete'>")
                        .append("<input type='hidden' name='id' value='").append(id).append("'>")
                        .append("<button>Loeschen</button></form> ");
                    html.append("<form method='post' action='/admin-action' style='display:inline;'>")
                        .append("<input type='hidden' name='action' value='edit'>")
                        .append("<input type='hidden' name='id' value='").append(id).append("'>")
                        .append("<input name='name' value='").append(name).append("'>")
                        .append("<input name='points' value='").append(points).append("'>")
                        .append("<button>Speichern</button></form></td></tr>");
                }
            } catch (SQLException e) {
                e.printStackTrace();
            }
            html.append("</table></body></html>");//Schließe die Tabelle und das HTML-Dokument ab
            byte[] resp = html.toString().getBytes(StandardCharsets.UTF_8);//Konvertiere den kompletten HTML-String in UTF-8-kodierte Bytes zum Senden über HTTP
            ex.getResponseHeaders().set("Content-Type", "text/html; charset=UTF-8");//Setze den Content-Type Header, damit der Browser weiß, dass es HTML mit UTF-8 ist
            ex.sendResponseHeaders(200, resp.length);
            ex.getResponseBody().write(resp);
            ex.close();//schließe Verbindung zum Client
        }
    }
    //Zeilen 234 bis 250 von ChatGPT
    private class AdminActionHandler implements HttpHandler {
        public void handle(HttpExchange ex) throws IOException {
            if (!isAuthenticated(ex)) {//Authentifizierung prüfen
                Headers headers = ex.getResponseHeaders();//holt Http Antwort Header
                headers.set("WWW-Authenticate", "Basic realm=\"Admin Bereich\"");// Browser zeigt Login-Feld
                ex.sendResponseHeaders(401, -1);// 401 Unauthorized
                ex.close();
                return;
            }
            // Formulardaten aus dem Request lesen (z. B. action=delete&id=3)
            String data = new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);// 3. Zerlege die POST-Daten in Key-Value-Paare (z.B. "action" → "delete", "id" → "3")
            Map<String, String> params = new HashMap<>();
            for (String p : data.split("&")) {// Einzelne Parameter durch & getrennt
                String[] kv = p.split("=");// Key und Wert durch = getrennt
                if (kv.length == 2)// URL-decode Schlüssel und Wert und speichere in Map
                    params.put(URLDecoder.decode(kv[0], "UTF-8"), URLDecoder.decode(kv[1], "UTF-8"));
            }
            //Datenbankverbindung öffnen
            try (Connection c = DriverManager.getConnection(DB_URL)) {
                String action = params.get("action");//je nach Aktion den passenden SQL-Befehl ausführen
                if ("reset".equals(action)) {
                    c.createStatement().execute("DELETE FROM leaderboard");
                } else if ("delete".equals(action)) {
                    try (PreparedStatement ps = c.prepareStatement("DELETE FROM leaderboard WHERE id=?")) {
                        ps.setInt(1, Integer.parseInt(params.get("id")));
                        ps.executeUpdate();
                    }
                } else if ("edit".equals(action)) {
                    try (PreparedStatement ps = c.prepareStatement("UPDATE leaderboard SET name=?, points=? WHERE id=?")) {
                        ps.setString(1, params.get("name"));
                        ps.setInt(2, Integer.parseInt(params.get("points")));
                        ps.setInt(3, Integer.parseInt(params.get("id")));
                        ps.executeUpdate();
                    }
                }
            } catch (Exception e) {
                e.printStackTrace();
            }

            ex.getResponseHeaders().set("Location", "/admin");//Nach erfolgreicher Bearbeitung den Client auf /admin umleiten
            ex.sendResponseHeaders(303, -1);
            ex.close();
        }
    }


    public static void main(String[] args) 
    {
        try 
        {
            SimpleHttpServer server = new SimpleHttpServer(8000);
            server.start();
        } catch (IOException exc) 
        {
            exc.printStackTrace();
        }
    }
}

