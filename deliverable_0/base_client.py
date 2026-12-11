# tcp_client.py

import socket
import struct

from build_packets import simulate_audio_packets
from settings import (
    MAX_PACKET_SIZE, 
    RECORDING_HEADER_FORMAT, 
    RECORDING_HEADER_SIZE, 
    PACKET_HEADER_FORMAT, 
    PACKET_HEADER_SIZE, 
    SERVER_IP, 
    SERVER_PORT
)



# Function: create audio packets from WAV file -------------------------------------------
def create_audio_packets():
    packets, total_bytes = simulate_audio_packets(plot=True)
    num_packets = len(packets)
    print(f'Total bytes: {total_bytes}, Number of packets: {num_packets}')
    
    return packets, total_bytes, num_packets



# Function: connect the client to the server ---------------------------------------------
# output: communication access to the server (main TCP connection)  
def connect_to_server(): 
    tcp_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_connection.connect((SERVER_IP, SERVER_PORT))
    print("Connected to", SERVER_IP)

    return tcp_connection 



# Function: receive messages from the server (for acknowledgement) -------------------------------------
def receive_message(tcp_connection):
    message = b''

    while not message.endswith(b'\n'): 
        chunk = tcp_connection.recv(1)

        if not chunk: 
            raise ConnectionError("Error: Header not acknowledged, server disconnected") 
        
        message += chunk 

    return message.decode().strip()


# Function: send recording header and wait for acknowledgement from the server --------------------------
def send_recording_header(tcp_connection, recording_ID, total_bytes, num_packets):
    
    # Construct the header information for the 30-min recording  
    header = struct.pack(RECORDING_HEADER_FORMAT, 
                         recording_ID, 
                         total_bytes, 
                         num_packets
                         )
    print(header)

    # send the header information to esrver 
    tcp_connection.sendall(header)
    print("Recording header sent")

    # Await reply/acknowledgement from the server before transmitting 
    reply = receive_message(tcp_connection)

    if reply != "HEADER RECEIVED": 
        raise RuntimeError(f"Unexpected server response: {reply}")

    print("Server acknowledged recording header")



# Send the raw audio bytes for the packet  
def send_packets(tcp_connection, packets, recording_ID): 

    # loop through each of the packets 
    for packet_ID, packet in enumerate(packets):

        # create each packet header 
        payload_size = len(packet)

        if payload_size > MAX_PACKET_SIZE: 
            raise ValueError("Packet exceeds maximum packet size!")

        packet_header = struct.pack(
            PACKET_HEADER_FORMAT, 
            recording_ID, 
            packet_ID, 
            payload_size
        )

        # send the packet header  
        tcp_connection.sendall(packet_header)
        
        # send the corresponding packet/payload
        tcp_connection.sendall(packet)

        print(f"Sent packet {packet_ID}: {payload_size} bytes") 



# Function: tell the server that all packets have been transmitted ------------------------------
def terminate_transfer(tcp_connection): 
    
    # Tell the server that all packets have been transmitted 
    tcp_connection.sendall(b"CLIENT: TRANSFER COMPLETE\n")

    # Wait for server acknowledgement 
    reply = receive_message(tcp_connection)

    if reply != "SERVER: TRANSFER COMPLETE ACKNOWLEDGED": 
        raise RuntimeError(f"Unexpected server response: {reply}")
    
    print("CLIENT: Recording transfer complete")





def main(): 

    # Connect to host 
    tcp_conn = connect_to_server()

    try: 

        # Create the audio packets and send the header to the server
        packets, total_bytes, num_packets = create_audio_packets()
        recording_ID = 1        # temporary ID for testing 

        #1. send recording header and wait for server acknowledgement 
        send_recording_header(tcp_conn, recording_ID, total_bytes, num_packets)

        #2. send individual audio packets 
        send_packets(tcp_conn, packets, recording_ID)

        #4. send transfer complete message
        terminate_transfer(tcp_conn)

        #5. wait for server final acknowledgement 

    finally: 
        tcp_conn.close()
        print("Client connection closed")


if __name__ == "__main__": 
    main()
