import socket
import os
import sys

# Define buffer size and cache folder
BUFFER_SIZE = 4096
CACHE_DIR = "cache"

# Ensure the cache directory exists
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)


def handle_client(client_socket):
    """Handle a single client connection and forward the HTTP request."""
    try:
        # Receive the HTTP request from the client
        request = client_socket.recv(BUFFER_SIZE).decode('utf-8', errors='ignore')
        if not request:
            return

        # Parse the request line (Assume it's a GET request)
        lines = request.split('\n')
        first_line = lines[0]
        parts = first_line.split(' ')
        if len(parts) < 2:
            return
        url = parts[1]

        # Create a valid cache file path
        cache_file_path = os.path.join(CACHE_DIR, url.replace('/', '_'))

        # Serve from cache if available
        if os.path.exists(cache_file_path):
            print(f"Serving cached content for {url}")
            with open(cache_file_path, 'rb') as f:
                client_socket.sendall(f.read())
            return

        # Extract hostname
        if "://" in url:
            host = url.split("://")[1].split("/")[0]
        else:
            host = url.split("/")[0]

        # Connect to target web server
        print(f"Fetching from web server: {host}")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as web_server:
            web_server.connect((host, 80))
            web_server.sendall(request.encode('utf-8'))

            # Receive response and cache it
            response = b""
            while True:
                data = web_server.recv(BUFFER_SIZE)
                if not data:
                    break
                response += data

            # Cache the response
            with open(cache_file_path, 'wb') as f:
                f.write(response)

            # Send response back to client
            client_socket.sendall(response)

    except Exception as e:
        print("Error handling client:", e)
    finally:
        client_socket.close()


def start_proxy_server(port):
    """Start the proxy server on a given port."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('0.0.0.0', port))
    server_socket.listen(5)

    print(f"Proxy server running on port {port}...")

    try:
        while True:
            client_socket, addr = server_socket.accept()
            print(f"Connection received from {addr}")
            handle_client(client_socket)
    except KeyboardInterrupt:
        print("\nProxy server shutting down...")
    finally:
        server_socket.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python proxy_server.py <port>")
        sys.exit(1)

    port = int(sys.argv[1])
    start_proxy_server(port)
