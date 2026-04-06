import socket
import os

HOST = '127.0.0.1'
PORT = 9090

def connect():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
    return s

def list_files():
    s = connect()
    s.send('LIST\r\n'.encode())
    response = s.recv(4096).decode()
    s.close()
    print("\n[FILES ON SERVER]")
    print(response.split('\r\n', 1)[1])

def upload_file(filepath):
    if not os.path.exists(filepath):
        print("[ERROR] File not found locally.")
        return
    filename = os.path.basename(filepath)
    filesize = os.path.getsize(filepath)
    s = connect()
    s.send(f'UPLOAD {filename} {filesize}\r\n'.encode())
    ack = s.recv(4096).decode()
    if ack == 'READY':
        with open(filepath, 'rb') as f:
            s.sendfile(f)
        response = s.recv(4096).decode()
        print(f"[UPLOAD] {response.split(chr(13)+chr(10), 1)[1]}")
    s.close()

def download_file(filename, save_path='.'):
    s = connect()
    s.send(f'DOWNLOAD {filename}\r\n'.encode())
    response = s.recv(4096).decode()
    status, body = response.split('\r\n', 1)
    if status == 'OK':
        filesize = int(body)
        s.send(b'ACK')
        received = b''
        while len(received) < filesize:
            chunk = s.recv(4096)
            received += chunk
        out_path = os.path.join(save_path, filename)
        with open(out_path, 'wb') as f:
            f.write(received)
        print(f"[DOWNLOAD] {filename} saved to {out_path}")
    else:
        print(f"[ERROR] {body}")
    s.close()

def delete_file(filename):
    s = connect()
    s.send(f'DELETE {filename}\r\n'.encode())
    response = s.recv(4096).decode()
    print(f"[DELETE] {response.split(chr(13)+chr(10), 1)[1]}")
    s.close()

def menu():
    print("\n====================================")
    print("   Mini Cloud Storage - Client")
    print("====================================")
    print("1. List files on server")
    print("2. Upload a file")
    print("3. Download a file")
    print("4. Delete a file")
    print("5. Exit")
    print("====================================")

if __name__ == '__main__':
    while True:
        menu()
        choice = input("Choose an option: ").strip()
        if choice == '1':
            list_files()
        elif choice == '2':
            path = input("Enter full path of file to upload: ").strip()
            upload_file(path)
        elif choice == '3':
            fname = input("Enter filename to download: ").strip()
            download_file(fname)
        elif choice == '4':
            fname = input("Enter filename to delete: ").strip()
            delete_file(fname)
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("[ERROR] Invalid choice.")