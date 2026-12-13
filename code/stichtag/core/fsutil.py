"""Atomic file replacement that survives Windows file locking (DECISIONS D92).

On Windows, a file that was just written or read can be held open briefly by another process (an antivirus scan, the
search indexer, a second reader), and os.replace onto or from it then fails with PermissionError ("Access is denied").
replace() retries for up to ~5 s before giving up, so a checkpoint, cache file or output.csv is still written atomically.
"""
import os
import time


def replace(src, dst, tries=100, wait=0.05):
    """os.replace(src, dst), retried on PermissionError."""
    for attempt in range(tries):
        try:
            return os.replace(src, dst)
        except PermissionError:
            if attempt == tries - 1:
                raise
            time.sleep(wait)
