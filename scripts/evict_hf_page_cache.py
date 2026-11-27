"""Ask the kernel to drop the page cache held for Hugging Face weight files (no root needed).

On a unified-memory machine (NVIDIA GB10) the page cache left behind by downloading or loading tens of
GB of weights competes with GPU allocations. posix_fadvise(DONTNEED) releases clean cached pages of
files this user owns; pages currently mapped by a process are left alone. Standard library only.
"""
import os
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".cache" / "huggingface" / "hub")
for path in root.rglob("*"):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size < 50 * 1024**2:
            continue
        fd = os.open(path, os.O_RDONLY)
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        finally:
            os.close(fd)
    except OSError:
        pass
