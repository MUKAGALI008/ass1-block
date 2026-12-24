"""SHA-256, implemented using the FIPS 180-4 algorithm."""

MASK = 0xffffffff

INITIAL = (
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
)

K = (
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5,
    0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc,
    0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7,
    0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3,
    0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5,
    0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
)


def rotate_right(value, bits):
    return ((value >> bits) | (value << (32 - bits))) & MASK


def sha256(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    message = bytearray(data)
    bit_length = len(message) * 8
    message.append(0x80)
    while len(message) % 64 != 56:
        message.append(0)
    for shift in range(56, -1, -8):
        message.append((bit_length >> shift) & 0xff)

    state = list(INITIAL)
    for offset in range(0, len(message), 64):
        words = []
        for i in range(offset, offset + 64, 4):
            word = (message[i] << 24) | (message[i + 1] << 16)
            word |= (message[i + 2] << 8) | message[i + 3]
            words.append(word)

        for i in range(16, 64):
            x = words[i - 15]
            y = words[i - 2]
            s0 = rotate_right(x, 7) ^ rotate_right(x, 18) ^ (x >> 3)
            s1 = rotate_right(y, 17) ^ rotate_right(y, 19) ^ (y >> 10)
            words.append((words[i - 16] + s0 + words[i - 7] + s1) & MASK)

        a, b, c, d, e, f, g, h = state
        for i in range(64):
            s1 = rotate_right(e, 6) ^ rotate_right(e, 11) ^ rotate_right(e, 25)
            choose = (e & f) ^ (~e & g)
            t1 = (h + s1 + choose + K[i] + words[i]) & MASK
            s0 = rotate_right(a, 2) ^ rotate_right(a, 13) ^ rotate_right(a, 22)
            majority = (a & b) ^ (a & c) ^ (b & c)
            t2 = (s0 + majority) & MASK
            h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK

        result = [a, b, c, d, e, f, g, h]
        for i in range(8):
            state[i] = (state[i] + result[i]) & MASK

    return "".join(f"{word:08x}" for word in state)


def changed_bits(first, second):
    difference = int(sha256(first), 16) ^ int(sha256(second), 16)
    count = 0
    while difference:
        count += difference & 1
        difference >>= 1
    return count


if __name__ == "__main__":
    print("SHA-256('')  =", sha256(""))
    print("SHA-256('abc') =", sha256("abc"))
    print("SHA-256('abd') =", sha256("abd"))
    print("Changed bits (abc -> abd):", changed_bits("abc", "abd"), "out of 256")
