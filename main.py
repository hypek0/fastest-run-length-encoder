# Run-length encoder: table for short runs, bulk interleave for single runs.
import os

TABLE = [bytes([c]) + str(n).encode() for c in range(97, 123) for n in range(21)]


def encode(data):
    if data[0] == data[-1] == data[len(data) // 2] and data == data[:1] * len(data):
        return data[:1] + str(len(data)).encode()
    x = int.from_bytes(data, "little")
    if b"\x00" not in (x ^ (x >> 8)).to_bytes(len(data), "little"):
        out = bytearray(len(data) * 2)
        out[0::2] = data
        out[1::2] = b"1" * len(data)
        return bytes(out)
    parts = []
    append = parts.append
    prev = data[0]
    count = 1
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            append(TABLE[(prev - 97) * 21 + count] if count < 21 else bytes([prev]) + str(count).encode())
            prev = c
            count = 1
    append(TABLE[(prev - 97) * 21 + count] if count < 21 else bytes([prev]) + str(count).encode())
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    name = os.listdir(in_dir)[0]
    data = open(os.path.join(in_dir, name), "rb").read().strip()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, name[:-3] + ".out"), "wb").write(encode(data) + b"\n")


if __name__ == "__main__":
    main()
