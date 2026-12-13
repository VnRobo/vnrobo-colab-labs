"""Copy only the four Control Lab inputs from your own Colab evidence ZIP."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile
import zlib

LIMITS = {
    "actor.onnx": 8 * 1024 * 1024,
    "manifest.json": 64 * 1024,
    "control-contract.json": 128 * 1024,
    "parity-vectors.json": 1024 * 1024,
}


def read_export(archive):
    files = {}
    with zipfile.ZipFile(archive) as bundle:
        for name, limit in LIMITS.items():
            entries = [i for i in bundle.infolist() if i.filename == "onnx-export/" + name]
            if len(entries) != 1:
                raise ValueError(f"Expected one {name}. Run evaluation, export and download the ZIP again.")
            entry = entries[0]
            if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError(f"Unexpected compression for {name}. Use the original notebook ZIP.")
            if not 0 < entry.file_size <= limit:
                raise ValueError(f"{name} is empty or larger than the Control Lab limit.")
            with bundle.open(entry) as stream:
                files[name] = stream.read(limit + 1)
            if len(files[name]) != entry.file_size:
                raise ValueError(f"Incomplete file: {name}")

    manifest = json.loads(files["manifest.json"].decode("utf-8"))
    if (not isinstance(manifest, dict)
            or manifest.get("format") != "vnrobo-playground-onnx-v1"
            or manifest.get("environment") != "G1JoystickFlatTerrain"
            or manifest.get("controlContractFile") != "control-contract.json"):
        raise ValueError("Use the G1 Playground export from this notebook.")
    for name, key in (("actor.onnx", "sha256"), ("control-contract.json", "controlContractSha256")):
        if hashlib.sha256(files[name]).hexdigest() != manifest.get(key):
            raise ValueError(f"{name} does not match the manifest. Export the files together again.")
    vectors = json.loads(files["parity-vectors.json"].decode("utf-8"))
    if not isinstance(vectors, list) or len(vectors) != 98 or manifest.get("paritySamples") != 98:
        raise ValueError("Expected 98 parity samples. Check the notebook export.")
    return files


def prepare(archive):
    files = read_export(archive)
    # Never extract archive paths or overwrite a previous run.
    output = Path(tempfile.mkdtemp(prefix="g1-lab-", dir=archive.parent))
    try:
        for name, data in files.items():
            with (output / name).open("xb") as stream:
                stream.write(data)
    except OSError:
        for name in files:
            (output / name).unlink(missing_ok=True)
        output.rmdir()
        raise
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    try:
        directory = prepare(parser.parse_args().archive)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, zlib.error, EOFError) as error:
        parser.exit(1, f"Could not prepare the export. {error}\n")
    print(f"Select the four files in {directory} together in Control Lab.")
    print("Chọn cùng lúc bốn tệp trong thư mục trên ở Control Lab.")
    print("The browser still needs to verify the actor. Trình duyệt sẽ kiểm tra mô hình.")
