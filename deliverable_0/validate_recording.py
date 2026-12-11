import os
import numpy as np
import matplotlib.pyplot as plt
import wave
from build_packets import simulate_audio_packets

file_path = "recording_1.bin"
SAMPLE_RATE = 48000

with open(file_path, "rb") as file: 
    audio_bytes = file.read()

audio = np.frombuffer(audio_bytes, dtype=np.int16)
print("Number of samples: ", len(audio))

time = np.arange(len(audio)) / SAMPLE_RATE

plt.figure()
plt.xlabel("Time (s)")
plt.ylabel("Amplitude")
plt.title("Validating received recording")
plt.plot(time, audio)

plt.grid()
plt.tight_layout()

__, expected_samples = simulate_audio_packets(plot=True)
print("Expected number of samples: ", expected_samples)
