#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a RAM FIT using the pinned SG350H kernel, DT and module set."""

from argparse import ArgumentParser
from hashlib import sha1, sha256
from pathlib import Path, PurePosixPath
from struct import pack, unpack_from
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZipFile
from zlib import crc32
import gzip
import stat


DONOR_NAME = "immortalwrt-zte-zx279133-star_sg350h-initramfs.itb"
DONOR_SIZE = 20665604
DONOR_SHA256 = "c6e5010d4b59dbb28d94b6ead8c44d94024c912d761b93fd5186b2d1855fc046"
# The ramdisk has inline gzip data with CRC32 and SHA-1 hashes in the FIT.
RAMDISK = ("images", "initrd-1")
PROTECTED = ("lib/modules", "lib/apk/db", "etc/modules.d", "etc/modules-boot.d")


def donor_fit(path):
    if path.suffix.lower() == ".zip":
        with ZipFile(path) as archive:
            entries = [
                info for info in archive.infolist()
                if info.filename.rsplit("/", 1)[-1] == DONOR_NAME
            ]
            if len(entries) != 1 or entries[0].file_size != DONOR_SIZE:
                raise ValueError("the ZIP must contain the pinned SG350H initramfs ITB")
            fit = archive.read(entries[0])
    else:
        if path.stat().st_size != DONOR_SIZE:
            raise ValueError("unexpected SG350H donor FIT size")
        fit = path.read_bytes()
    if sha256(fit).hexdigest() != DONOR_SHA256:
        raise ValueError("donor FIT SHA-256 mismatch")
    return fit


def align4(offset):
    return (offset + 3) & ~3


def fit_layout(fit):
    header = list(unpack_from(">10I", fit))
    magic, total, tree, strings, _, _, _, _, strings_size, tree_size = header
    if (magic != 0xd00dfeed or total != len(fit) or
            tree + tree_size > strings or strings + strings_size > total):
        raise ValueError("unexpected inline FIT layout")

    nodes, properties = [], {}
    pos = tree
    while pos < tree + tree_size:
        token, = unpack_from(">I", fit, pos)
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = fit.index(b"\0", pos, tree + tree_size)
            nodes.append(fit[pos:end].decode("ascii"))
            pos = align4(end + 1)
        elif token == 2:  # FDT_END_NODE
            nodes.pop()
        elif token == 3:  # FDT_PROP
            length, key_offset = unpack_from(">2I", fit, pos)
            entry = pos
            pos += 8
            end = fit.index(b"\0", strings + key_offset, strings + strings_size)
            key = fit[strings + key_offset:end].decode("ascii")
            properties[tuple(nodes[1:]), key] = (entry, fit[pos:pos + length])
            pos = align4(pos + length)
        elif token == 9:  # FDT_END
            return header, properties
        elif token != 4:  # FDT_NOP
            break
    raise ValueError("invalid FIT structure")


def newc_index(cpio):
    entries = {}
    pos = 0
    while pos + 110 <= len(cpio):
        header = cpio[pos:pos + 110]
        if not header.startswith(b"070701"):
            break
        fields = [int(header[i:i + 8], 16) for i in range(6, 110, 8)]
        pos += 110
        name_size, size = fields[11], fields[6]
        end = pos + name_size
        if not name_size or end > len(cpio) or cpio[end - 1] != 0:
            break
        name = cpio[pos:end - 1].decode()
        if name == "TRAILER!!!":
            if size or any(cpio[align4(end):]):
                break
            return entries
        pos = align4(align4(end) + size)
        if pos > len(cpio):
            break
        entries[PurePosixPath(name).as_posix()] = (fields[1], fields[4])
    raise ValueError("invalid donor newc ramdisk")


def newc_entry(name, mode, ino, data=b""):
    encoded = name.encode("utf-8") + b"\0"
    fields = (ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(encoded), 0)
    header = ("070701" + "".join(f"{field:08x}" for field in fields)).encode("ascii")
    prefix = header + encoded
    return prefix + b"\0" * (-len(prefix) % 4) + data + b"\0" * (-len(data) % 4)


def overlay_newc(root, donor_entries):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError("overlay root must be a directory")
    entries = []

    def visit(directory):
        for path in sorted(directory.iterdir()):
            name = path.relative_to(root).as_posix()
            if name == "TRAILER!!!":
                raise ValueError("reserved cpio entry name")
            if any(name == prefix or name.startswith(prefix + "/")
                   for prefix in PROTECTED):
                raise ValueError(f"overlay cannot replace donor ABI files: {name}")
            mode = path.lstat().st_mode
            previous = donor_entries.get(name)
            if stat.S_ISDIR(mode):
                if previous and not stat.S_ISDIR(previous[0]):
                    raise ValueError(f"overlay directory conflicts with donor: {name}")
                if not previous:
                    entries.append(newc_entry(name, mode & 0o40777, len(entries) + 1))
                visit(path)
            elif stat.S_ISREG(mode):
                if previous and (not stat.S_ISREG(previous[0]) or previous[1] != 1):
                    raise ValueError(f"overlay must replace a standalone file: {name}")
                entries.append(newc_entry(name, mode & 0o100777, len(entries) + 1,
                                          path.read_bytes()))
            else:
                raise ValueError(f"overlay supports only directories and regular files: {name}")

    visit(root)
    if not entries:
        return b""
    return b"".join(entries) + newc_entry("TRAILER!!!", 0, 0)


def update_ramdisk(fit, overlay):
    header, properties = fit_layout(fit)
    ramdisk = gzip.decompress(properties[RAMDISK, "data"][1])
    additions = overlay_newc(overlay, newc_index(ramdisk))
    if not additions:
        return fit
    # Linux initramfs accepts consecutive newc archives within the gzip stream.
    combined = ramdisk + b"\0" * (-len(ramdisk) % 4) + additions
    compressed = gzip.compress(combined, compresslevel=9, mtime=0)
    replacements = {
        (RAMDISK, "data"): compressed,
        (RAMDISK + ("hash-1",), "value"): pack(">I", crc32(compressed)),
        (RAMDISK + ("hash-2",), "value"): sha1(compressed).digest(),
    }
    growth = 0
    for key, value in sorted(replacements.items(),
                             key=lambda item: properties[item[0]][0], reverse=True):
        start, old = properties[key]
        payload = pack(">I", len(value)) + fit[start + 4:start + 8]
        payload += value + b"\0" * (-len(value) % 4)
        fit = fit[:start] + payload + fit[align4(start + 8 + len(old)):]
        growth += align4(len(value)) - align4(len(old))
    header[1] += growth  # totalsize
    header[3] += growth  # off_dt_strings
    header[9] += growth  # size_dt_struct
    result = pack(">10I", *header) + fit[40:]
    _, result_props = fit_layout(result)
    expected = {key: value for key, (_, value) in properties.items()}
    expected.update(replacements)
    if expected != {key: value for key, (_, value) in result_props.items()}:
        raise ValueError("generated FIT failed property verification")
    return result


def publish(output, data):
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, prefix=f".{output.name}.", delete=False) as tmp:
        stage = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.close()
            stage.chmod(0o644)
            stage.replace(output)
        finally:
            stage.unlink(missing_ok=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--overlay", type=Path)
    args = parser.parse_args()
    try:
        if args.donor.resolve() == args.output.resolve():
            raise ValueError("output must differ from the donor input")
        if args.overlay and args.overlay.resolve() in args.output.resolve().parents:
            raise ValueError("output must be outside the overlay tree")
        result = donor_fit(args.donor)
        if args.overlay:
            result = update_ramdisk(result, args.overlay)
        publish(args.output, result)
    except (BadZipFile, OSError, ValueError) as error:
        parser.exit(1, f"sg350h-npu-initramfs: {error}\n")
    print(f"{sha256(result).hexdigest()}  {args.output}")


if __name__ == "__main__":
    main()
