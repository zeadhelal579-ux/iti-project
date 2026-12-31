"""Restore an exact model artifact from repository-sized chunks when needed."""
from hashlib import sha256
from pathlib import Path
import tempfile

def restore_model(path: Path, expected_sha256: str) -> None:
    if path.is_file():
        return
    parts = sorted((path.parent / "parts").glob("house_price.pkl.part*"))
    if not parts:
        raise FileNotFoundError(f"Model file not found: {path}")
    digest = sha256()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            for part in parts:
                chunk = part.read_bytes()
                digest.update(chunk)
                handle.write(chunk)
            handle.flush()
            if digest.hexdigest() != expected_sha256:
                raise ValueError("Model chunks do not match the trained artifact checksum")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
