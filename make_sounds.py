import wave, struct, math, os

# Make sure we are inside the right folder
os.makedirs("game", exist_ok=True)

def create_beep(filename, freq=440, duration=0.1, volume=0.5):
    framerate = 44100
    n_samples = int(framerate * duration)
    amplitude = int(volume * 32767)
    with wave.open(filename, 'w') as wav:
        wav.setparams((1, 2, framerate, n_samples, 'NONE', 'not compressed'))
        for i in range(n_samples):
            val = int(amplitude * math.sin(2 * math.pi * freq * (i / framerate)))
            wav.writeframes(struct.pack('<h', val))

# 🎯 Create the sound files
create_beep("game/hit.wav", freq=600, duration=0.05)   # short click
create_beep("game/wall.wav", freq=400, duration=0.08)  # deeper tone
create_beep("game/score.wav", freq=900, duration=0.15) # higher tone

print("✅ Sounds created successfully in 'game/' folder!")
