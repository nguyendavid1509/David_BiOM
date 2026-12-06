# tcp_client.py

import socket


HOST = '192.168.0.3' # david_nguyen Pi 4 IP 
PORT = 5000

# Setup function to connect the client to the server
def connect_to_server(): 
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.connect((HOST, PORT))

    print("Connected to", HOST)
    return server_socket 


# Connect to host 
client_socket = connect_to_server()


# Wait for user input and transmit messages 
while True:
    # replace with audio packet transmission 
    message = input("Enter message: ")
    client_socket.sendall(message.encode())  # convert to bytes then send

    # Termination sequence 
    reply = client_socket.recv(1024).decode()
    print("Server response: ", reply)
    if reply == "TERMINATE": 
        break

