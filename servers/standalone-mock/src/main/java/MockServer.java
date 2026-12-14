import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public final class MockServer {
    private static final int MAX_BODY = 8 * 1024 * 1024;
    private static final int MAX_HEADERS = 16384;

    public static void main(String[] args) throws IOException {
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 == args.length
                    || !Set.of("--bind", "--port", "--service", "--scenario").contains(args[i])
                    || options.putIfAbsent(args[i], args[i + 1]) != null) {
                throw new IllegalArgumentException("Expected unique --bind, --port, --service or --scenario options");
            }
        }
        var bind = InetAddress.getByName(options.getOrDefault("--bind", "127.0.0.1"));
        int port = Integer.parseInt(options.getOrDefault("--port", "1344"));
        String service = options.getOrDefault("--service", "avscan");
        String scenario = options.getOrDefault("--scenario", "clean");
        if (!bind.isLoopbackAddress() || !service.matches("[a-zA-Z0-9_-]+")
                || !Set.of("clean", "infected", "unavailable").contains(scenario)) {
            throw new IllegalArgumentException("Use a loopback address, a simple service name and a supported scenario");
        }

        try (var listener = new ServerSocket()) {
            listener.bind(new InetSocketAddress(bind, port));
            System.out.println("READY " + listener.getLocalPort());
            while (true) {
                try (var connection = listener.accept()) {
                    try {
                        connection.setSoTimeout(3000);
                        handle(connection, service, scenario);
                    } catch (IOException e) {
                        System.err.println("Exchange failed: " + e.getMessage());
                    }
                }
            }
        }
    }

    private static void handle(Socket socket, String service, String scenario) throws IOException {
        var input = new BufferedInputStream(socket.getInputStream());
        var output = socket.getOutputStream();
        var digest = sha256();
        int received = 0;
        String status;
        String payload = "";
        try {
            String[] start = line(input).split(" ", -1);
            if (start.length != 3 || !start[0].equals("REQMOD") || !start[2].equals("ICAP/1.0")) {
                throw new InvalidRequest();
            }
            URI target;
            try {
                target = URI.create(start[1]);
            } catch (IllegalArgumentException e) {
                throw new InvalidRequest();
            }
            if (!"icap".equals(target.getScheme()) || target.getHost() == null
                    || !("/" + service).equals(target.getRawPath())
                    || target.getRawQuery() != null || target.getRawFragment() != null) {
                throw new InvalidRequest();
            }

            var headers = headers(input);
            String layout = headers.getOrDefault("encapsulated", "");
            if (!layout.matches("req-hdr=0, *req-body=[0-9]+")) {
                throw new InvalidRequest();
            }
            int offset = number(layout.substring(layout.lastIndexOf('=') + 1), 10, MAX_HEADERS);
            byte[] http = new byte[offset];
            new DataInputStream(input).readFully(http);
            String httpText = new String(http, StandardCharsets.US_ASCII);
            if (offset < 4 || httpText.indexOf("\r\n\r\n") != offset - 4) {
                throw new InvalidRequest();
            }

            String previewHeader = headers.get("preview");
            int preview = previewHeader == null ? MAX_BODY : number(previewHeader, 10, MAX_BODY);
            var first = chunks(input, digest, preview, previewHeader != null);
            received = first.size();
            boolean partial = previewHeader != null && !first.eof();
            if (partial && received != preview) {
                throw new InvalidRequest();
            }
            if (partial && scenario.equals("clean")) {
                send(output, "ICAP/1.0 100 Continue\r\nISTag: \"mock\"\r\n\r\n");
                received += chunks(input, digest, MAX_BODY - received, false).size();
            }

            if (scenario.equals("infected")) {
                status = "200 OK";
                payload = "HTTP/1.1 403 Forbidden\r\nX-Virus-ID: Synthetic.Mock\r\n\r\n";
            } else if (scenario.equals("unavailable")) {
                status = "503 Service Unavailable";
            } else if ("204".equals(headers.get("allow")) || (previewHeader != null && !partial)) {
                status = "204 No Content";
            } else {
                status = "400 Bad Request";
            }
        } catch (InvalidRequest e) {
            status = "400 Bad Request";
        }
        String layout = payload.isEmpty() ? "null-body=0" : "res-hdr=0, null-body=" + payload.length();
        send(output, "ICAP/1.0 " + status + "\r\nISTag: \"mock\"\r\nConnection: close\r\n"
                + "Encapsulated: " + layout + "\r\n\r\n" + payload);
        System.out.printf("RESULT %s %s bytes=%d sha256=%s%n",
                scenario, status.substring(0, 3), received, HexFormat.of().formatHex(digest.digest()));
    }

    private static Map<String, String> headers(InputStream input) throws IOException {
        var result = new HashMap<String, String>();
        int remaining = MAX_HEADERS;
        for (String value; !(value = line(input)).isEmpty();) {
            remaining -= value.length() + 2;
            int colon = value.indexOf(':');
            if (remaining < 0 || colon <= 0) {
                throw new InvalidRequest();
            }
            String name = value.substring(0, colon).toLowerCase(Locale.ROOT);
            if (result.putIfAbsent(name, value.substring(colon + 1).trim()) != null) {
                throw new InvalidRequest();
            }
        }
        return result;
    }

    private record Body(int size, boolean eof) {}

    private static Body chunks(InputStream input, MessageDigest digest, int limit, boolean preview)
            throws IOException {
        byte[] buffer = new byte[8192];
        int received = 0;
        while (true) {
            String header = line(input);
            boolean eof = preview && header.equals("0; ieof");
            int size = eof ? 0 : number(header, 16, limit - received);
            if (size == 0) {
                if (!line(input).isEmpty()) {
                    throw new InvalidRequest();
                }
                return new Body(received, eof);
            }
            int remaining = size;
            while (remaining > 0) {
                int count = input.read(buffer, 0, Math.min(remaining, buffer.length));
                if (count < 0) {
                    throw new InvalidRequest();
                }
                digest.update(buffer, 0, count);
                remaining -= count;
            }
            if (!line(input).isEmpty()) {
                throw new InvalidRequest();
            }
            received += size;
        }
    }

    private static int number(String value, int radix, int limit) throws InvalidRequest {
        try {
            if (!value.matches(radix == 16 ? "[0-9a-fA-F]+" : "[0-9]+")) {
                throw new InvalidRequest();
            }
            int parsed = Integer.parseInt(value, radix);
            if (parsed > limit) {
                throw new InvalidRequest();
            }
            return parsed;
        } catch (NumberFormatException e) {
            throw new InvalidRequest();
        }
    }

    private static String line(InputStream input) throws IOException {
        var bytes = new ByteArrayOutputStream();
        for (int next; (next = input.read()) != -1 && bytes.size() < MAX_HEADERS;) {
            if (next == '\r' && input.read() == '\n') {
                return bytes.toString(StandardCharsets.US_ASCII);
            }
            if (next < 32 || next > 126) {
                break;
            }
            bytes.write(next);
        }
        throw new InvalidRequest();
    }

    private static void send(OutputStream out, String text) throws IOException {
        out.write(text.getBytes(StandardCharsets.US_ASCII));
        out.flush();
    }

    private static MessageDigest sha256() {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private static final class InvalidRequest extends IOException {}
}
