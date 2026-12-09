# tcp_client.py

import socket
import struct

from build_packets import simulate_audio_packets, PACKET_SIZE
from settings import HEADER_FORMAT, HEADER_SIZE, SERVER_IP, SERVER_PORT



# create the audio packets to be sent to the server
def create_audio_packets():
    packets, total_bytes = simulate_audio_packets(plot=True)
    num_packets = len(packets)
    print(f'Total bytes: {total_bytes}, Number of packets: {num_packets}')
    
    return packets, total_bytes, num_packets


# send header and wait for acknowledgement from the server 
def send_header(tcp_connection, total_bytes, num_packets):
    
    # construct the header with the total bytes and number of packets
    header = struct.pack(HEADER_FORMAT, 
                         total_bytes,       # automatically formats as 4-bytes unsigned integer
                         num_packets)
    print(header)
    
    tcp_connection.sendall(header)

    # wait for acknowledgement from the server
    ack = tcp_connection.recv(1024).decode()
    print("Server response: ", ack)





# ------------------------- connecting the client to the server -----------------------------------------
# output: communication access to the server (main TCP connection)  
def connect_to_server(): 
    tcp_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_connection.connect((SERVER_IP, SERVER_PORT))

    print("Connected to", SERVER_IP)
    return tcp_connection 


# # ------------------------- data handling before transmitting to the server -----------------------------
# # input: the main TCP connection (connection to the server)
# def data_transfer_to_server(tcp_connection):

#     # TO BE REPLACED WITH AUDIOMOTH DATA BYTE PACKETS
#     # Transmit the headers and data packets to the server

#     for data in data_packets:
#         print("Sending data: ", data)
#         print("Data length: ", len(data))
#         tcp_connection.sendall(data)     # send byte packets 

#     # TO BE PLACED IN HEADER 
#     # return sum(len(d) for d in data_packets), len(data_packets)  # return total bytes sent and number of packets sent


# Connect to host 
tcp_conn = connect_to_server()

# Create the audio packets and send the header to the server
packets, total_bytes, num_packets = create_audio_packets()

# Wait for user input and transmit messages 
while True:
    # send data from the client to server
    # data_transfer_to_server(tcp_conn)
    send_header(tcp_conn, total_bytes, num_packets)

    # Termination sequence 
    reply = tcp_conn.recv(1024).decode()
    # print("Server response: ", reply)
    # if reply == "TERMINATE": 
    #     break

