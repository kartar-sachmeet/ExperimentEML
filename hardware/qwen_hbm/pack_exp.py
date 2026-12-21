"""Compress each 64-bit Q30 exponential segment to one exact 36-bit word."""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def predict(base):
    return sum(base >> i for i in [10, 11, 16, 21]) - (base >> 13) - (base >> 18)


def pack():
    words = (HERE.parent / "qwen_fixed/exp.hex").read_text().splitlines()
    assert len(words) == 512
    for word in words:
        base, delta = divmod(int(word, 16), 1 << 32)
        correction = delta - predict(base)
        assert 2**30 <= base < 2**31 and 0 <= correction < 64
        yield f"{(correction << 30) | (base - 2**30):09x}"


if __name__ == "__main__":
    (HERE / "exp36.hex").write_text("\n".join(pack()) + "\n")
