"""Container-side exporter. The host independently validates every frame."""
import json
import os
import stat
import subprocess
import sys

outputs = json.loads(sys.argv[1])
status = subprocess.run(
    [sys.executable, '-I', '-B', '-'],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
)
if status.returncode:
    sys.exit(1)
for name, maximum in outputs:
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > maximum:
            sys.exit(1)
        sys.stdout.buffer.write(info.st_size.to_bytes(8, 'big'))
        remaining = info.st_size
        while remaining:
            block = source.read(min(65536, remaining))
            if not block:
                sys.exit(1)
            sys.stdout.buffer.write(block)
            remaining -= len(block)
