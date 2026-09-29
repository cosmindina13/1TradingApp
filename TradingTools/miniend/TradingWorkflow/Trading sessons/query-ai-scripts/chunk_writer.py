#!/usr/bin/env python3
"""
chunk_writer.py — Automate chunked file writes for models that drop large tool-call args.

Problem: dots-3-note-preview:free drops tool-call arguments > ~8KB. write_file fails.
Old workaround: manually split into chunks, write each, stitch back. 4+ calls per file.

Solution: this script does it in ONE call.
  - Write mode: takes full content, splits at safe boundaries, writes each chunk, verifies.
  - Reassemble mode: reads _chunk_*.txt files in order, stitches into target.

Usage:
  python chunk_writer.py --target "path/to/file.md" --content "full content here"
  python chunk_writer.py --target "path/to/file.md" --from-file "source.md"
  cat big_file.md | python chunk_writer.py --target "path/to/file.md"
  python chunk_writer.py --target "path/to/file.md" --reassemble
  python chunk_writer.py --target "path/to/file.md" --reassemble --chunk-dir "path/to/chunks"
"""

import argparse
import os
import re
import sys
from pathlib import Path

# Safe ceiling: tested on dots-3-note-preview:free. 5KB works, 10KB drops.
# Keep chunks at 80% of ceiling for safety margin.
MAX_CHUNK_BYTES = int(os.environ.get("CHUNK_MAX_BYTES", 6500))


def split_at_safe_boundaries(content: str, max_bytes: int) -> list[str]:
    """Split content into chunks at paragraph/table boundaries, never mid-row."""
    if len(content.encode("utf-8")) <= max_bytes:
        return [content]

    chunks = []
    remaining = content

    while remaining:
        if len(remaining.encode("utf-8")) <= max_bytes:
            chunks.append(remaining)
            break

        # Try to find a safe split point within the last 20% of the chunk budget
        search_start = int(max_bytes * 0.6)
        search_end = max_bytes
        window = remaining[search_start:search_end]

        # Priority 1: paragraph break (double newline)
        idx = window.rfind("\n\n")
        if idx != -1:
            split_at = search_start + idx + 2
        else:
            # Priority 2: table row boundary (newline followed by | or header)
            idx = window.rfind("\n|")
            if idx != -1:
                split_at = search_start + idx + 1
            else:
                # Priority 3: any newline
                idx = window.rfind("\n")
                if idx != -1:
                    split_at = search_start + idx + 1
                else:
                    # Fallback: hard cut (shouldn't happen with markdown)
                    split_at = max_bytes

        chunk = remaining[:split_at]
        chunks.append(chunk)
        remaining = remaining[split_at:]

    return chunks


def write_chunks(content: str, target: str, chunk_dir: str) -> list[str]:
    """Split content, write each chunk, verify. Returns list of chunk paths."""
    target_path = Path(target)
    chunk_path = Path(chunk_dir)
    chunk_path.mkdir(parents=True, exist_ok=True)

    # Clean old chunks for this target
    pattern = re.compile(rf"_{re.escape(target_path.stem)}_chunk_\d+\.txt$")
    for f in chunk_path.iterdir():
        if pattern.match(f.name):
            f.unlink()

    chunks = split_at_safe_boundaries(content, MAX_CHUNK_BYTES)
    written = []

    for i, chunk in enumerate(chunks):
        chunk_name = f"_{target_path.stem}_chunk_{i:03d}.txt"
        chunk_file = chunk_path / chunk_name
        chunk_file.write_text(chunk, encoding="utf-8", newline="")

        # Verify
        written_bytes = chunk_file.stat().st_size
        expected_bytes = len(chunk.encode("utf-8"))
        if written_bytes != expected_bytes:
            raise RuntimeError(
                f"Chunk {i} write mismatch: expected {expected_bytes}, got {written_bytes}"
            )

        # Verify content integrity
        with open(chunk_file, "r", encoding="utf-8", newline="") as rf:
                read_back = rf.read()
        if read_back != chunk:
            raise RuntimeError(f"Chunk {i} content mismatch on read-back")

        written.append(str(chunk_file))
        print(f"  ✅ Chunk {i}: {len(chunk.encode('utf-8'))} bytes → {chunk_file.name}")

    return written


def reassemble(target: str, chunk_dir: str) -> str:
    """Read _chunk_*.txt files in order, stitch into target."""
    target_path = Path(target)
    chunk_path = Path(chunk_dir)

    pattern = re.compile(rf"_{re.escape(target_path.stem)}_chunk_(\d+)\.txt$")
    chunk_files = []

    for f in chunk_path.iterdir():
        m = pattern.match(f.name)
        if m:
            chunk_files.append((int(m.group(1)), f))

    if not chunk_files:
        raise RuntimeError(f"No chunks found matching pattern for {target_path.stem}")

    chunk_files.sort(key=lambda x: x[0])

    # Verify sequence is contiguous
    indices = [c[0] for c in chunk_files]
    expected = list(range(len(chunk_files)))
    if indices != expected:
        raise RuntimeError(f"Chunk sequence gap: expected {expected}, got {indices}")

    full_content = ""
    for idx, fpath in chunk_files:
        with open(fpath, "r", encoding="utf-8", newline="") as rf:
            chunk = rf.read()
        full_content += chunk
        print(f"  ✅ Read chunk {idx}: {len(chunk.encode('utf-8'))} bytes from {fpath.name}")

    # Write target
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(full_content, encoding="utf-8", newline="")

    # Verify
    written_bytes = target_path.stat().st_size
    expected_bytes = len(full_content.encode("utf-8"))
    if written_bytes != expected_bytes:
        raise RuntimeError(f"Target write mismatch: expected {expected_bytes}, got {written_bytes}")

    print(f"\n✅ Reassembled: {len(full_content.encode('utf-8'))} bytes → {target}")
    return full_content


def main():
    parser = argparse.ArgumentParser(
        description="Chunked file writer for models that drop large tool-call args"
    )
    parser.add_argument("--target", required=True, help="Target file path")
    parser.add_argument("--content", default=None, help="Full content to write")
    parser.add_argument("--from-file", default=None, help="Read content from this file")
    parser.add_argument("--reassemble", action="store_true",
                        help="Reassemble from existing chunks instead of writing")
    parser.add_argument("--chunk-dir", default=None,
                        help="Directory for chunk files (default: same dir as target)")
    parser.add_argument("--keep-chunks", action="store_true",
                        help="Keep chunk files after reassembly (default: delete)")
    args = parser.parse_args()

    target = os.path.abspath(args.target)
    chunk_dir = args.chunk_dir or os.path.dirname(target)

    if args.reassemble:
        print(f"🔄 Reassembling {target} from chunks in {chunk_dir}...")
        reassemble(target, chunk_dir)
        if not args.keep_chunks:
            # Clean up chunks
            target_path = Path(target)
            pattern = re.compile(rf"_{re.escape(target_path.stem)}_chunk_\d+\.txt$")
            for f in Path(chunk_dir).iterdir():
                if pattern.match(f.name):
                    f.unlink()
                    print(f"  🗑️  Removed {f.name}")
        return

    # Write mode
    if args.content is not None:
        content = args.content
    elif args.from_file:
        content = Path(args.from_file).read_text(encoding="utf-8")
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        parser.error("Need --content, --from-file, or stdin pipe")

    total_bytes = len(content.encode("utf-8"))
    print(f"📝 Writing {total_bytes} bytes to {target}...")
    print(f"   Chunk ceiling: {MAX_CHUNK_BYTES} bytes")
    print(f"   Chunk dir: {chunk_dir}")

    chunks = write_chunks(content, target, chunk_dir)

    # Reassemble immediately
    print(f"\n🔄 Reassembling...")
    reassemble(target, chunk_dir)

    # Clean up chunks
    target_path = Path(target)
    pattern = re.compile(rf"_{re.escape(target_path.stem)}_chunk_\d+\.txt$")
    for f in Path(chunk_dir).iterdir():
        if pattern.match(f.name):
            f.unlink()
            print(f"  🗑️  Removed {f.name}")

    print(f"\n✅ Done! {len(chunks)} chunks → {target} ({total_bytes} bytes)")


if __name__ == "__main__":
    main()
