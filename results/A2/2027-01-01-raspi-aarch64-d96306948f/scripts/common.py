from pathlib import Path
from datetime import datetime,timezone
import hashlib,subprocess,json
CAMPAIGN=Path(__file__).resolve().parent.parent
ROOT=Path(__file__).resolve().parents[4]
WORK=ROOT/".work/a2-native-aarch64-codex"
SOURCE=ROOT/".work/a1-codex/source"
REVISION="d96306948f915be86de7628784408d8e57e6074c"
def utc(): return datetime.now(timezone.utc).isoformat()
def public(s): return s.replace(str(Path.home()),"$HOME")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
