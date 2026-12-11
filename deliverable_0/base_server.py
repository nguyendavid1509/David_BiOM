# Script: tcp_server.py

import socket
import struct 
import os

from settings import (
    MAX_PACKET_SIZE, 
    RECORDING_HEADER_FORMAT, 
    RECORDING_HEADER_SIZE, 
    PACKET_HEADER_FORMAT, 
    PACKET_HEADER_SIZE, 
    SERVER_IP, 
    SERVER_PORT
)

# Create the directory to store audio 
os.makedirs("received_audio", exist_ok=True)

# ------------------------- setting up the socket -----------------------------------------
host = ''       # can be set empty to listen to any client 


# Function: setup server and bind to the port ----------------------------------------------
def setup_server(): 
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # setup for internet communication + TCP 
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # avoid reuse error msg
    print("Socket created.")

    try:
        server.bind((host, SERVER_PORT))  # bind the socket to the host and port
    except socket.error as msg:
        print("Bind failed", msg[0], msg[1])
        raise

    print("Socket bind complete.")
    return server



# Function: server starts listening for a client ------------------------------------
# input: server that has been setup and bound to the WiFi connection
# output: access to the connected client (main TCP connection)   
def advertise_server(server): 
    print("Server started. Waiting for connection...")
    server.listen(1)  # allows only one client to connect 

    # client has connected
    client_conn, addr = server.accept()
    print ("Connection from: ", addr)
    return client_conn, addr



# Function: ensures that the socket receives a complete payload/header ---------------------
def receive_exact(tcp_connection, num_bytes): 
    data = bytearray()

    while len(data) < num_bytes: 
        chunk = tcp_connection.recv(num_bytes - len(data))

        if not chunk: 
            raise ConnectionError("Error: connection closed suddenly")

        data.extend(chunk)

    return bytes(data)



# Function: receive messages from the client (for acknowledgement) -------------------------------------
def receive_message(tcp_connection):
    message = b''

    while not message.endswith(b'\n'): 
        chunk = tcp_connection.recv(1)

        if not chunk: 
            raise ConnectionError("Error: Header not acknowledged, server disconnected") 
        
        message += chunk 

    return message.decode().strip()



# Function: try to receive the header from the client and send acknowledgement -----------------------------
def receive_recording_header(tcp_connection):
    header = receive_exact(tcp_connection, RECORDING_HEADER_SIZE)  
    recording_ID, total_bytes, num_packets = struct.unpack(RECORDING_HEADER_FORMAT, header)

    message = f"Recording ID: {recording_ID}, Total bytes: {total_bytes}, Number of packets: {num_packets}"
    print(message) 

    # Send acknowledgement 
    tcp_connection.sendall(b"HEADER RECEIVED\n")

    return recording_ID, total_bytes, num_packets


# Function: receive the packet headers and packets from the client; write to a file -----------------------
def receive_packets(tcp_connection, file_path, recording_ID, total_bytes, num_packets):

    bytes_received = 0

    with open(file_path, 'wb') as audio_file: 

        for expected_packet_ID in range(num_packets): 

            # receive the packet header 
            header = receive_exact(tcp_connection, PACKET_HEADER_SIZE)
            received_recording_ID, packet_ID, payload_size = struct.unpack(PACKET_HEADER_FORMAT, header)

            # validate the packet header
            if received_recording_ID != recording_ID: 
                raise ValueError("Incorrect recording ID")
            
            if packet_ID != expected_packet_ID: 
                raise ValueError("Unexpected packet ID")
            
            if not (0 < payload_size <= MAX_PACKET_SIZE): 
                raise ValueError("Payload size is outside of boundaries")
            
            if bytes_received + payload_size > total_bytes: 
                raise ValueError("Received too many bytes")

            # receive the exact audio payload 
            packet = receive_exact(tcp_connection, payload_size)
            bytes_received += payload_size

            # write to local storage 
            audio_file.write(packet)

            print(f"Received packet {packet_ID}: {payload_size} bytes")


    # validate total recording size
    if bytes_received != total_bytes: 
        raise ValueError("Recording size does not match header")

    print(f"Successfully received recording {recording_ID}: {bytes_received} bytes")
    



# Function: main server pipeline to receive the recording header, packets, and termination event
def handle_communication(tcp_connection): 
    
    try: 
        #1. Receive the recording header 
        recording_ID, total_bytes, num_packets = receive_recording_header(tcp_connection)

        #2. Prepare the output file/array 
        file_path = f"received_audio/recording_{recording_ID}.bin"

        #3. Receive all audio packet headers and packets  
        receive_packets(tcp_connection, file_path, recording_ID, total_bytes, num_packets)

        #4. Wait for client to terminate transfer 
        command = receive_message(tcp_connection)

        if command != "CLIENT: TRANSFER COMPLETE": 
            raise ValueError("Invalid transfer completion message")

        #5 Acknowledge successful transfer
        tcp_connection.sendall(b"SERVER: TRANSFER COMPLETE ACKNOWLEDGED\n")
        print("SERVER: Recording transfer complete")

    except Exception as e: 
        print("Transfer error:", e)
    
    finally: 
        tcp_connection.close()
        print("Client disconnected")





def main(): 
    # Setup the server and start advertising for clients 
    server_socket = setup_server()

    # Once client has been connected, wait for messages 
    while True:
        try: 
            client_socket, addr = advertise_server(server_socket)
            handle_communication(client_socket)

        except Exception as e: 
            print("Server error: ", e)

if __name__ == "__main__": 
    main()