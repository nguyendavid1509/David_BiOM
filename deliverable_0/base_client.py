# tcp_client.py

import socket
import struct
from datetime import datetime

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



# Function: create audio packets from WAV file --------------------------------------------------------------------------------------------------  
def create_audio_packets():
    packets, total_bytes = simulate_audio_packets(plot=True)
    num_packets = len(packets)
    print(f'Total bytes: {total_bytes}, Number of packets: {num_packets}')

    # create recording_ID 
    time_now = datetime.now()
    recording_ID = time_now.strftime("%Y_%m_%d_%H_%M")
    
    return packets, total_bytes, num_packets, recording_ID




# Main class definition for the client-ended TCP functionality ---------------------------------------------------------------------------------------  // 
class TCP_client_end():
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.tcp_connection = None 
        self.recording_ID = None


    # Method: connect the client to the server ---------------------------------------------------------------
    def connect_to_server(self): 
        # update object attribute
        self.tcp_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.tcp_connection.connect((self.host, self.port))
        print("Connected to", self.host)


    # Method: receive messages from the server (for acknowledgement) -----------------------------------------
    def receive_message(self):
        message = b''

        while not message.endswith(b'\n'): 
            chunk = self.tcp_connection.recv(1)

            if not chunk: 
                raise ConnectionError("Error: Header not acknowledged, server disconnected") 
            
            message += chunk 

        return message.decode().strip()     


    # Method: send recording header, wait for acknowledgement from the server --------------------------------
    def send_recording_header(self, recording_ID, total_bytes, num_packets):
        self.recording_ID = recording_ID    # for use by send_packets

        
        # Construct the header information for the 30-min recording  
        header = struct.pack(RECORDING_HEADER_FORMAT, 
                            recording_ID.encode("ascii"), 
                            total_bytes, 
                            num_packets
                            )
        print(header)

        # send the header information to server
        self.tcp_connection.sendall(header)
        print("Recording header sent")

        # Await reply/acknowledgement from the server before transmitting 
        reply = self.receive_message()

        if reply != "HEADER RECEIVED": 
            raise RuntimeError(f"Unexpected server response: {reply}")

        print("Server acknowledged recording header. Continue to send packets")


    # Method: send the raw audio bytes for the packet ---------------------------------------------------------
    def send_packets(self, packets): 

        # CHECK: validate the number of packets before transmission 

        # loop through each of the packets 
        for packet_ID, packet in enumerate(packets):

            # create each packet header 
            payload_size = len(packet)

            if not (0 < payload_size <= MAX_PACKET_SIZE): 
                raise ValueError("Sending invalid packet size!")

            packet_header = struct.pack(
                PACKET_HEADER_FORMAT, 
                self.recording_ID.encode("ascii"), 
                packet_ID, 
                payload_size
            )

            # send the packet header and payload
            self.tcp_connection.sendall(packet_header + packet)

            print(f"Sent packet {packet_ID}: {payload_size} bytes") 


    # Method: tell the server that all packets have been transmitted ---------------------------------------
    def terminate_transfer(self): 
        
        # Tell the server that all packets have been transmitted 
        self.tcp_connection.sendall(b"CLIENT: TRANSFER COMPLETE\n")

        # Wait for server acknowledgement 
        reply = self.receive_message()

        if reply != "SERVER: TRANSFER COMPLETE ACKNOWLEDGED": 
            raise RuntimeError(f"Unexpected server response: {reply}")
        
        print("CLIENT: Recording transfer complete")


    # Method: terminate the client connection 
    def terminate_connection(self): 
        self.tcp_connection.close()
        print("Client connection closed")

# END TCP_client_end class definition --------------------------------------------------------------------------------------------------------- //





def main(): 

    # Create client-ended TCP connection
    raspberry_client = TCP_client_end(SERVER_IP, SERVER_PORT)

    # Connect to host server 
    raspberry_client.connect_to_server()


    try: 

        # Create the audio packets and send the header to the server
        packets, total_bytes, num_packets, recording_ID = create_audio_packets()

        #1. send recording header and wait for server acknowledgement 
        raspberry_client.send_recording_header(recording_ID, total_bytes, num_packets)

        #2. send individual audio packets 
        raspberry_client.send_packets(packets)

        #4. send transfer complete message
        raspberry_client.terminate_transfer()

        #5. wait for server final acknowledgement 

    finally: 
        raspberry_client.terminate_connection()


if __name__ == "__main__": 
    main()
