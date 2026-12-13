"""Remove display identifiers without re-encoding a screenshot or changing its color tables."""
from pathlib import Path
import struct


def clean_display(data: bytes) -> bytes:
    """Handle the single-segment ICC profiles produced by the capture workflow."""
    signature = b"ICC_PROFILE\0"
    start = data.find(signature)
    if start < 0:
        return data
    if (start < 4 or data[start - 4:start - 2] != b"\xff\xe2"
            or data[start + 12:start + 14] != b"\x01\x01"
            or data.find(signature, start + 1) >= 0):
        raise ValueError("Unexpected or split JPEG ICC profile")
    end = start - 2 + int.from_bytes(data[start - 2:start], "big")
    base = start + 14
    profile = data[base:end]
    if (end > len(data) or len(profile) < 132 or profile[36:40] != b"acsp"
            or int.from_bytes(profile[:4], "big") != len(profile)):
        raise ValueError("Invalid ICC header")
    table_end = 132 + 12 * int.from_bytes(profile[128:132], "big")
    if table_end > len(profile):
        raise ValueError("Truncated ICC tag table")
    tags = list(struct.iter_unpack(">4sII", profile[132:table_end]))
    display = None
    for name, offset, size in tags:
        if offset < table_end or offset + size > len(profile):
            raise ValueError("Invalid ICC tag bounds")
        if name == b"mmod":
            if (display is not None or size != 40 or profile[offset:offset + 8] != b"mmod" + bytes(4)
                    or profile[8] != 2 or any(profile[84:100])):
                raise ValueError("Unsupported ICC display metadata")
            display = offset
    if display is None:
        return data
    if any(name != b"mmod" and offset < display + 40 and offset + size > display
           for name, offset, size in tags):
        raise ValueError("Overlapping ICC display metadata")
    # ColorSync CMMakeAndModelType has an eight-byte header and a 32-byte device record.
    return data[:base + display + 8] + bytes(32) + data[base + display + 40:]


def save_capture(source, target):
    """Check the temporary JPEG before replacing the previous capture."""
    Path(target).write_bytes(clean_display(Path(source).read_bytes()))


def check_screenshots(root: Path):
    for path in root.rglob("*"):
        if path.suffix.lower() not in {".jpg", ".jpeg"} or not path.is_file():
            continue
        data = path.read_bytes()
        try:
            if clean_display(data) != data:
                raise ValueError("ICC display metadata still present")
        except ValueError as error:
            raise ValueError(f"{path}: {error}") from error
