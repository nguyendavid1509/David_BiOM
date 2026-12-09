import struct

SAMPLE_FREQUENCY = 48000
PACKET_SIZE = 1024

# MAGIC NUMBERS FOR HEADER AND FOOTER
HEADER_FORMAT = '!II'  # Format for two unsigned integers (total_bytes, num_packets)
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

# Server IP and Port
# SERVER_IP = '192.168.0.3' # david_nguyen Pi 4 IP 
SERVER_IP = '10.152.189.156' 

SERVER_PORT = 5000