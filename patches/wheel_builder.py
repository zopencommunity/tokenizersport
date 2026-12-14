import base64, hashlib, sys, zipfile
from pathlib import Path
import subprocess

so_path, pkg_src, dist_dir, dist_name, pytag = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
plat = subprocess.run(
    [sys.executable, "-c", "import sysconfig; print(sysconfig.get_platform().replace('-','_').replace('.','_')"],
    capture_output=True, text=True).stdout.strip()
so = Path(so_path).read_bytes()
entries = {}
pkg = Path(pkg_src)
if pkg.is_dir():
    for p in sorted(pkg.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        entries[p.as_posix()] = p.read_bytes()
entries["tokenizers/tokenizers.abi3.so"] = so
NL = chr(10)
metadata = NL.join([
    "Metadata-Version: 2.1",
    "Name: tokenizers",
    "Version: " + dist_name.split("-", 1)[1],
    "Summary: Fast State-of-the-Art Tokenizers optimized for Research and Production",
    "Requires-Python: >=3.10",
    "Classifier: Programming Language :: Rust",
    "License: Apache-2.0",
    ""])
wheel_meta = NL.join([
    "Wheel-Version: 1.0",
    "Generator: zopen-tokenizers-port",
    "Root-Is-Purelib: false",
    "Tag: " + pytag + "-abi3-" + plat,
    ""])

def record_entry(name, data):
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
    return name + ",sha256=" + digest + "," + str(len(data))

whl_name = dist_name + "-cp312-abi3-" + plat + ".whl"
out = Path(dist_dir) / whl_name
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    recs = []
    for name, data in entries.items():
        zi = zipfile.ZipInfo(name)
        zi.external_attr = (0o755 if name.endswith(".so") else 0o644) << 16
        z.writestr(zi, data)
        recs.append(record_entry(name, data))
    dm = dist_name + ".dist-info"
    z.writestr(dm + "/METADATA", metadata)
    z.writestr(dm + "/WHEEL", wheel_meta)
    recs.append(record_entry(dm + "/METADATA", metadata.encode()))
    recs.append(record_entry(dm + "/WHEEL", wheel_meta.encode()))
    recs.append(dm + "/RECORD,,")
    z.writestr(dm + "/RECORD", NL.join(recs))
print("built", whl_name, "with", len(entries), "entries")
