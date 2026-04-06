import socket
import os
import threading

HOST = '127.0.0.1'
PORT = 9090
STORAGE_DIR = 'server_files'

os.makedirs(STORAGE_DIR, exist_ok=True)

def handle_client(conn, addr):
    print(f"[CONNECTED] {addr}")
    try:
        while True:
            data = conn.recv(4096).decode()
            if not data:
                break

            lines = data.strip().split('\r\n')
            request_line = lines[0].split()
            method = request_line[0]

            # LIST
            if method == 'LIST':
                files = os.listdir(STORAGE_DIR)
                response = 'OK\r\n' + '\n'.join(files) if files else 'OK\r\nNo files found.'
                conn.send(response.encode())

            # UPLOAD <filename> <filesize>
            elif method == 'UPLOAD':
                filename = request_line[1]
                filesize = int(request_line[2])
                conn.send('READY'.encode())
                received = b''
                while len(received) < filesize:
                    chunk = conn.recv(4096)
                    received += chunk
                filepath = os.path.join(STORAGE_DIR, filename)
                with open(filepath, 'wb') as f:
                    f.write(received)
                conn.send(f'OK\r\nFile {filename} uploaded successfully.'.encode())
                print(f"[UPLOAD] {filename} ({filesize} bytes)")

            # DOWNLOAD <filename>
            elif method == 'DOWNLOAD':
                filename = request_line[1]
                filepath = os.path.join(STORAGE_DIR, filename)
                if os.path.exists(filepath):
                    filesize = os.path.getsize(filepath)
                    conn.send(f'OK\r\n{filesize}'.encode())
                    conn.recv(4)  # wait for ACK
                    with open(filepath, 'rb') as f:
                        conn.sendfile(f)
                    print(f"[DOWNLOAD] {filename}")
                else:
                    conn.send('ERROR\r\nFile not found.'.encode())

            # DELETE <filename>
            elif method == 'DELETE':
                filename = request_line[1]
                filepath = os.path.join(STORAGE_DIR, filename)
                if os.path.exists(filepath):
                    os.remove(filepath)
                    conn.send(f'OK\r\nFile {filename} deleted.'.encode())
                    print(f"[DELETE] {filename}")
                else:
                    conn.send('ERROR\r\nFile not found.'.encode())

            else:
                conn.send('ERROR\r\nUnknown command.'.encode())

    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        conn.close()
        print(f"[DISCONNECTED] {addr}")

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"[SERVER STARTED] Listening on {HOST}:{PORT}")
    print(f"[STORAGE] Files stored in: {STORAGE_DIR}/\n")
    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

if __name__ == '__main__':
    start_server()