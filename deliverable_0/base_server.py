# Script: tcp_server.py

import socket
import struct 
from settings import HEADER_FORMAT, HEADER_SIZE, SERVER_PORT
# ------------------------- setting up the socket -----------------------------------------
host = ''

RECORDING_PERIOD = 2 * 60 * 60      # 2-hour recording window 
TRANSMISSION_FREQUENCY = 30 * 60    # transmit every 30 minutes
N_TRANSMISSIONS = RECORDING_PERIOD / TRANSMISSION_FREQUENCY





data_queue = []

def setup_server(): 
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # setup for internet communication + TCP 
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # avoid reuse error msg
    print("Socket created.")

    try:
        server.bind((host, SERVER_PORT))  # bind the socket to the host and port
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

# try to receive the header from the client and send acknowledgement
def receive_header(tcp_connection):
    header = tcp_connection.recv(8)  # receive the header (8 bytes)
    total_bytes, num_packets = struct.unpack(HEADER_FORMAT, header)

    message = f"Received header: Total bytes = {total_bytes}, Number of packets = {num_packets}"
    print(message) 
    
    tcp_connection.sendall("header received".encode())
    tcp_connection.close()
    print("Server has disconnected from the client.")




# # ------------------------ handle data transfer -------------------------------------------
# def data_transfer_to_client(tcp_connection, data_queue): 
#     data_count = 0

#     # client needs to send a request to terminate the server connection after all data has been sent
#     # to be included in the header of the data transfer function

#     while data_count < N_TRANSMISSIONS: 
#         print("Data count: ", data_count)
        
#         # receive data from the client 
#         data = tcp_connection.recv(1024)    # can specify the max number of bytes per transfer  

#         # function to store the data (in the queue)
#         data_queue.append(data)
#         data_count += 1
#         print("Received: ", data)

#         # Send acknowledgement or termination byte 
#         if data_count == N_TRANSMISSIONS: 
#             tcp_connection.sendall("TERMINATE".encode())
#         else: 
#             tcp_connection.sendall("Message received".encode())            

#     # verify the recordings have been stored
#     print("Number of recordings collected and stored: ", len(data_queue))
#     print(data_queue)

#     # close the connection with the client 
#     tcp_connection.close()
#     print("Client has disconnected.")



# Setup the server and start advertising for clients 
server_socket = setup_server()

# Once client has been connected, wait for messages 
while True:
    try: 
        client_socket, addr = advertise_server(server_socket)
        receive_header(client_socket)

        # data_transfer_to_client(client_socket, data_queue)
    except Exception as e: 
        print("Server error: ", e)
