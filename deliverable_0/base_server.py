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



# Main class definition for the server-ended TCP functionality ---------------------------------------------------------------------------------------  // 
class TCP_server_end(): 
    def __init__(self, port, file_path): 
        self.host = ''
        self.port = port
        self.server = None
        self.connection = None

        self.file_path = file_path

    # Method: setup server and bind to the port --------------------------------------------------------------------------------------------
    def setup_server(self): 

        # Create the directory to store audio 
        os.makedirs(self.file_path, exist_ok=True)

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # setup for internet communication + TCP 
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # avoid reuse error msg
        print("Socket created.")

        try:
            self.server.bind((self.host, self.port))  # bind the socket to the host and port
        except socket.error as msg:
            print("Bind failed", msg[0], msg[1])
            raise

        print("Socket bind complete.")
        return self.server


    # Method: server starts listening for a client ----------------------------------------------------------------------------------------
    def accept_connection(self): 
        print("Server started. Waiting for connection...")
        self.server.listen(1)  # allows only one client to connect 

        # client has connected
        self.connection, addr = self.server.accept()
        print ("Connection from: ", addr)
        return self.connection, addr



    # Method: ensures that the socket receives a complete payload/header as specified by the client-sent headers ---------------------------
    def receive_exact(self, num_bytes): 
        data = bytearray()

        while len(data) < num_bytes: 
            chunk = self.connection.recv(num_bytes - len(data))

            if not chunk: 
                raise ConnectionError("Error: connection closed suddenly")

            data.extend(chunk)

        return bytes(data)



    # Method: receive messages from the client (for acknowledgement) -----------------------------------------------------------------------
    def receive_message(self):
        message = b''

        while not message.endswith(b'\n'): 
            chunk = self.connection.recv(1)

            if not chunk: 
                raise ConnectionError("Error: Header not acknowledged, server disconnected") 
            
            message += chunk 

        return message.decode().strip()



    # Method: try to receive the header from the client and send acknowledgement ----------------------------------------------------------
    def receive_recording_header(self):
        header = self.receive_exact(RECORDING_HEADER_SIZE)  
        recording_ID, total_bytes, num_packets = struct.unpack(RECORDING_HEADER_FORMAT, header)

        # Decode recording ID 
        recording_ID = recording_ID.rstrip(b'\x00').decode("ascii")
                                            
        message = f"Recording ID: {recording_ID}, Total bytes: {total_bytes}, Number of packets: {num_packets}"
        print(message) 

        # Send acknowledgement 
        self.connection.sendall(b"HEADER RECEIVED\n")

        return recording_ID, total_bytes, num_packets


    # Method: receive the packet headers and packets from the client; write to a file ----------------------------------------------------
    def receive_packets(self, file_path, recording_ID, total_bytes, num_packets):

        bytes_received = 0

        with open(file_path, 'wb') as audio_file: 

            for expected_packet_ID in range(num_packets): 

                # receive the packet header 
                header = self.receive_exact(PACKET_HEADER_SIZE)
                received_recording_ID, packet_ID, payload_size = struct.unpack(PACKET_HEADER_FORMAT, header)

                # decode the recording ID 
                received_recording_ID = received_recording_ID.rstrip(b'\x00').decode("ascii")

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
                packet = self.receive_exact(payload_size)
                bytes_received += payload_size

                # write to local storage 
                audio_file.write(packet)

                print(f"Received packet {packet_ID}: {payload_size} bytes")


        # validate total recording size
        if bytes_received != total_bytes: 
            raise ValueError("Recording size does not match header")

        print(f"Successfully received recording {recording_ID}: {bytes_received} bytes")


    # Method: disconnecting client and server after transmission and reset instance attributes ----------------------------------------------
    def close_connection(self): 
        if self.connection: 
            self.connection.close()
            self.connection = None

    # Method: shutdown the server 
    def close_server(self): 
        if self.server: 
            self.server.close()
            self.server = None


    # Function: main server pipeline to receive the recording header, packets, and termination event -----------------------------------------
    def handle_communication(self): 
        
        try: 
            #1. Receive the recording header 
            recording_ID, total_bytes, num_packets = self.receive_recording_header()

            #2. Prepare the output file/array 
            directory = f"{self.file_path}/recording_{recording_ID}.bin"

            #3. Receive all audio packet headers and packets  
            self.receive_packets(directory, recording_ID, total_bytes, num_packets)

            #4. Wait for client to terminate transfer 
            command = self.receive_message()

            if command != "CLIENT: TRANSFER COMPLETE": 
                raise ValueError("Invalid transfer completion message")

            #5 Acknowledge successful transfer
            self.connection.sendall(b"SERVER: TRANSFER COMPLETE ACKNOWLEDGED\n")
            print("SERVER: Recording transfer complete")

        except Exception as e: 
            print("Transfer error:", e)
        
        finally: 
            self.close_connection()
            print("Client and server disconnected")





def main(): 
    # Setup the server
    raspberry_server = TCP_server_end(SERVER_PORT, "recordings")
    raspberry_server.setup_server()


    # Once client has been connected, wait for messages 
    while True:
        try: 
            raspberry_server.accept_connection()
            raspberry_server.handle_communication()

        except Exception as e: 
            print("Server error: ", e)

if __name__ == "__main__": 
    main()