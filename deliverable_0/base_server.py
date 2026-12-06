# Script: tcp_server.py

import socket

# ------------------------- setting up the socket -----------------------------------------
host = ''
port = 5000

RECORDING_PERIOD = 2 * 60 * 60      # 2-hour recording window 
TRANSMISSION_FREQUENCY = 30 * 60    # transmit every 30 minutes
N_TRANSMISSIONS = RECORDING_PERIOD / TRANSMISSION_FREQUENCY

data_queue = []

def setup_server(): 
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # setup for internet communication + TCP 
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # avoid reuse error msg
    print("Socket created.")

    try:
        server.bind((host, port))
    except socket.error as msg:
        print("Bind failed", msg[0], msg[1])

    print("Socket bind complete.")
    return server

# ----------------------- server starts listening for a client  ---------------------------
# input: server that has been setup and bound to the WiFi connection
# output: access to the connected client (main TCP connection)   
def advertise_server(server): 
    print("Server started. Waiting for connection...")
    server.listen(1)  # allows only one client to connect 

    # client has connected
    client_conn, addr = server.accept()
    print ("Connection from: ", addr)
    return client_conn, addr

# ------------------------ handle data transfer -------------------------------------------
def data_transfer_to_client(tcp_connection, data_queue): 
    data_count = 0

    while data_count < N_TRANSMISSIONS: 
        print("Data count: ", data_count)
        
        # receive data from the client 
        data = tcp_connection.recv(1024)    # specify the max number of bytes per transfer
        data = data.decode()    

        # function to store the data (in the queue)
        data_queue.append(data)
        data_count += 1
        print("Received: ", data)

        # Send acknowledgement or termination byte 
        if data_count == N_TRANSMISSIONS: 
            tcp_connection.sendall("TERMINATE".encode())
        else: 
            tcp_connection.sendall("Message received".encode())            

    # verify the recordings have been stored
    print("Number of recordings collected and stored: ", len(data_queue))
    print(data_queue)

    # close the connection with the client 
    tcp_connection.close()
    print("Client has disconnected.")



# Setup the server and start advertising for clients 
server_socket = setup_server()

# Once client has been connected, wait for messages 
while True:
    try: 
        client_socket, addr = advertise_server(server_socket)
        data_transfer_to_client(client_socket, data_queue)
    except Exception as e: 
        print("Server error: ", e)



