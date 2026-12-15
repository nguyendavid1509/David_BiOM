import struct

SAMPLE_FREQUENCY = 48000
MAX_PACKET_SIZE = 8192


# Server IP and Port ----------------------------------------------------------------------------------
SERVER_IP = '192.168.0.3' # david_nguyen Pi 4 IP 
# SERVER_IP = '10.152.189.156' 
SERVER_PORT = 5000


# Header for each 30-minute recording -----------------------------------------------------------------
'''
recording_ID: 32-character date-time string  (32 bytes)
total_bytes: 64-bit integer (8 bytes)
num_packets: 32-bit integer (4 bytes)
'''
RECORDING_HEADER_FORMAT = '!32sQI'  # I and Q are for 4-byte and 8-byte integers respectively 
RECORDING_HEADER_SIZE = struct.calcsize(RECORDING_HEADER_FORMAT)


# Header for each packet -----------------------------------------------------------------------------
'''
recording_ID: 32-character date-time string (32 bytes)
packet_ID: 32-bit integer (4 bytes)
payload_size: 32-bit integer (4 bytes)
'''
PACKET_HEADER_FORMAT = '!32sII'
PACKET_HEADER_SIZE = struct.calcsize(PACKET_HEADER_FORMAT)

