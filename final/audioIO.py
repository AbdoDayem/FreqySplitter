import sounddevice as sd
import numpy as np
from scipy.signal import ShortTimeFFT
from scipy.signal.windows import hann
import random
SR = 48000
BLOCK = 1024


def hzToBark(f):
    return (26.81 * f) / (1960 + f) - 0.53
def barkToHz(z):
    return 1960 * (z + 0.53) / (26.28 - z)

def generateSplit(type, length, f, lowerFreq=0, upperFreq=16000, overlap=0.5):
    sharp = 1 / max(overlap, 1e-6) - 1
    if type == 'bark':
        arr = np.linspace(hzToBark(lowerFreq), hzToBark(upperFreq), length+1)
        centers = (arr[:-1] + arr[1:]) / 2
        step = arr[1] - arr[0]
        centers = np.concatenate(([centers[0] - step], centers, [centers[-1] + step]))
        weights = np.zeros((length, len(f)))
        print(barkToHz(arr))
        for i in range(length):
            one_hot = np.zeros(length + 2)
            one_hot[i + 1] = 1.0
            w = np.interp(hzToBark(f), centers, one_hot)
            w = np.clip((w - 0.5) * sharp + 0.5, 0, 1)
            w = 0.5 - 0.5 * np.cos(np.pi * w)
            weights[i] = w

        return weights
    elif type == 'octave':
        arr = np.linspace(np.log2(lowerFreq + 1), np.log2(upperFreq), length+1)
        centers = (arr[:-1] + arr[1:]) / 2
        step = arr[1] - arr[0]
        centers = np.concatenate(([centers[0] - step], centers, [centers[-1] + step]))
        weights = np.zeros((length, len(f)))
        for i in range(length):
            one_hot = np.zeros(length + 2)
            one_hot[i + 1] = 1.0
            w = np.interp(np.log2(np.maximum(f, 1e-6)), centers, one_hot)
            w = np.clip((w - 0.5) * sharp + 0.5, 0, 1)
            w = 0.5 - 0.5 * np.cos(np.pi * w)
            weights[i] = w

        return weights

    
print(sd.query_devices())
SFT = ShortTimeFFT(win=hann(512, sym=False), hop=128, fs=SR)
Sx = SFT.stft(np.zeros(512 * 3))
f = SFT.f
weights = generateSplit('bark', 2, f, 100, 15000, 0)



def test(x, fs):
    SFT = ShortTimeFFT(win=hann(512, sym=False), hop=128, fs=fs)
    Sx = SFT.stft(x)
    f = SFT.f


    channels = []
    for w in weights:
        Sx_band = Sx * w[:, None]
        channels.append(SFT.istft(Sx_band, k1=len(x)))
    channels = np.array(channels, dtype=np.float32)


    return channels

buf = np.zeros(3 * BLOCK, dtype=np.float32)

with sd.InputStream(device=2, samplerate=SR, channels=1, blocksize=BLOCK, dtype='float32') as instream, \
     sd.OutputStream(device=3, samplerate=SR, channels=2, blocksize=BLOCK, dtype='float32') as outstream:
    while True:
        data, overflowed = instream.read(BLOCK)

        samples = data[:, 0]

        buf[:-BLOCK] = buf[BLOCK:]     
        buf[-BLOCK:] = samples         

        bands = test(buf, SR)   
        bands = bands[:, BLOCK:2 * BLOCK]

        out = np.ascontiguousarray(bands.T)

        underflowed = outstream.write(out)
        if underflowed:
            print("underflow")