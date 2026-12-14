"""Rebuild self-contained educational drawings from the approved Luna scene."""
import hashlib
import json
from pathlib import Path
import struct
import sys

import demo_project as demo

DEST = Path(__file__).resolve().parents[1] / "static" / "examples"
LABELS = {
    "room": ("Camera 07 · Solo simulazione", "Room 07 · Simulation only"),
    "page": ("Camera 07", "Room 07"),
    "floor": ("Camere 01–30", "Rooms 01–30"),
    "sign": ("Cartellino", "Door hanger"), "outline": ("Contorno", "Outline"),
    "moon": ("Luna e stelle", "Moon and stars"), "first": ("Non", "Non"),
    "second": ("Disturbare", "Disturbare"), "digits": ("Numero", "Number"),
}
TEXT = ("height_mm", "line_height_mm", "letter_spacing_mm")


def template(source):
    raw = source.read_bytes()
    size = struct.unpack_from("<I", raw, 8)[0]
    manifest = raw[48:48+size]
    if raw[:8] != b"SPARKPK5" or hashlib.sha256(manifest).digest() != raw[16:48]:
        raise ValueError("Invalid source container")
    objects = json.loads(manifest)["document"]["objects"]
    if len(objects) != 155:
        raise ValueError("Expected the original template and thirty copies")
    return objects[5:]


def tags(objects, single):
    kind = "room" if single else "floor"
    size = (112, 214) if single else (990, 606)
    sheet = demo.Sheet(kind, "page" if single else kind, size, ["engrave", "cut"])
    for n in ([7] if single else range(1, 31)):
        group = objects[5*(n-1):5*n]
        label = f"{n:02}"
        if [o["content_source"]["Text"]["content"] for o in group[2:]] != ["NON", "DISTURBARE", label]:
            raise ValueError("Unrecognised lettering")
        if group[0]["size"] != [74, 176]:
            raise ValueError("Unexpected tag size")
        names = []
        for i, (name, obj) in enumerate(zip(("outline", "moon", "first", "second", "digits"), group)):
            # Exclude original import metadata, variable history, asset bindings and file paths.
            data = None
            if i >= 2:
                old = obj["content_source"]["Text"]
                data = {"Text": dict(content=old["content"], font_family="Roboto", font_style="Regular",
                                     font_weight=400, italic=False, welded=False, bend_angle_degrees=0,
                                     font_data=[], face_index=0, monoline=False, horizontal_align=1,
                                     vertical_align=1, uppercase=False, **{k: float(old[k]) for k in TEXT})}
            names.append(name + label)
            x, y = obj["origin"]
            offset = (19-113, 19-22) if single else (14+98*((n-1) % 10)-113, 14+196*((n-1)//10)-22)
            sheet.put(names[-1], "engrave" if i else "cut", {"Path": {"ops": obj["geometry"]["Path"]["ops"]}},
                      [x + offset[0], y + offset[1]], obj["size"], filled=i != 0, source=data)
            if i:
                sheet.objects[-1]["nesting_role"] = "follower"
        if not single:
            sheet.group("sign" + label, names)
    return sheet


def main(source):
    objects = template(source)
    fonts = Path(demo.FONT).parent
    font = (fonts / "Roboto-Regular.ttf").read_bytes()
    asset = hashlib.sha256(b"SparkLine asset v1\0" + struct.pack("<BII", 2, 0, 0) + font).hexdigest()
    if asset != "ab44aafbd041c82f6609b3f3eda94ae6f0c257d9531ce12e37c3483459312cd6":
        raise ValueError("The bundled font no longer matches the lettering")
    (DEST / "Roboto-LICENSE.txt").write_bytes(
        (fonts / "COPYRIGHT.txt").read_bytes() + b"\n" + (fonts / "LICENSE.txt").read_bytes())
    demo.NAMES.update(LABELS)
    demo.SCENES.update(room=lambda font: tags(objects, True), floor=lambda font: tags(objects, False))
    for language, files in [("it", ["camera-07", "camere-01-30", "alfabeto", "profilo"]),
                            ("en", ["room-07", "rooms-01-30", "alphabet", "skyline"])]:
        for scene, filename in zip(("room", "floor", "alfabeto", "skyline"), files):
            output = DEST / (filename + ".spark")
            demo.write(output, language, scene)
            raw = output.read_bytes()
            manifest = json.loads(raw[48:])
            if manifest["assets"] or manifest["bindings"]:
                raise ValueError("Only vector artwork can be shared")
            # An editable Text requires an embedded font. Use the application's
            # licensed Roboto, never font bytes from a working project.
            records = b""
            if scene in ("room", "floor"):
                manifest["assets"] = [dict(id=asset, kind="font_raw", width=0, height=0, raw_len=len(font))]
                manifest["bindings"] = [{"asset_id": asset, "location": {
                    "slot": "content_text_font", "object_id": obj["id"]}}
                    for obj in manifest["document"]["objects"] if "content_source" in obj]
                records = (bytes.fromhex(asset) + struct.pack("<BIIQQ", 2, 0, 0, len(font), len(font))
                           + hashlib.sha256(font).digest() + font)
            for layer in manifest["document"]["layers"]:
                for stage in layer["program"]["stages"]:
                    # The preview skips zero-power stages. Only the single-room
                    # simulation uses a non-zero placeholder, never a material preset.
                    stage["recipe"]["power_percent"] = 1.0 if scene == "room" else 0.0
            payload = json.dumps(manifest, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
            output.write_bytes(raw[:8] + struct.pack("<II", len(payload), len(manifest["assets"]))
                               + hashlib.sha256(payload).digest() + payload + records)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
