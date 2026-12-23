#!/usr/bin/env python3
"""Encode input lines using run-length encoding."""

import os
from pathlib import Path


_SMALL_COUNTS = tuple(
    tuple(bytes((letter,)) + str(count).encode() for count in range(1, 21))
    for letter in range(ord("a"), ord("z") + 1)
)


def _encode(data: bytes) -> bytes:
    if not data:
        return b"\n"

    size = len(data)
    first = data[0]

    if data[size // 2] == first and data[-1] == first:
        if data == bytes((first,)) * size:
            return bytes((first,)) + str(size).encode() + b"\n"

    if size > 1:
        value = int.from_bytes(data, "little")
        differences = (value ^ (value >> 8)) & ((1 << (8 * (size - 1))) - 1)
        difference_bytes = differences.to_bytes(size - 1, "little")

        if b"\0" not in difference_bytes:
            interleaved = bytearray(size * 2 + 1)
            interleaved[0:-1:2] = data
            interleaved[1:-1:2] = b"1" * size
            interleaved[-1] = 10
            return bytes(interleaved)

    parts = []
    append = parts.append
    small_counts = _SMALL_COUNTS
    previous = first
    run_count = 1

    for byte in data[1:]:
        if byte == previous:
            run_count += 1
        else:
            if run_count < 21:
                append(small_counts[previous - 97][run_count - 1])
            else:
                append(bytes((previous,)) + str(run_count).encode())
            previous = byte
            run_count = 1

    if run_count < 21:
        append(small_counts[previous - 97][run_count - 1])
    else:
        append(bytes((previous,)) + str(run_count).encode())

    append(b"\n")
    return b"".join(parts)


def main() -> None:
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    input_path = next(path for path in input_dir.iterdir() if path.is_file())

    with input_path.open("rb") as source:
        data = source.read().rstrip(b"\r\n")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / (input_path.stem + ".out")

    with output_path.open("wb") as destination:
        destination.write(_encode(data))


if __name__ == "__main__":
    main()
