"""Time and byte-check a generated snapshot on an explicitly named serial port."""
import argparse
from pathlib import Path
import time


def check(port, fixtures, repeats):
    import serial

    request = (fixtures/"request.bin").read_bytes()
    expected = (fixtures/"response.bin").read_bytes()
    if len(request) != 1951 or len(expected) != 2601:
        raise ValueError("Wrong fixture size")
    with serial.Serial(port, 1_000_000, timeout=2, write_timeout=2) as link:
        link.reset_input_buffer()
        for i in range(repeats):
            start = time.perf_counter_ns()
            if link.write(request) != len(request):
                raise IOError("Short request write")
            response = link.read(len(expected))
            ms = (time.perf_counter_ns() - start)/1e6
            if response != expected:
                raise ValueError(f"Frame {i+1}: received {len(response)} bytes; expected exact simulation words")
            print(f"Frame {i+1}: {ms:.3f} ms, all 325 words matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if args.repeats <= 0:
        parser.error("--repeats must be positive")
    check(args.port, args.fixtures, args.repeats)
