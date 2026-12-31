"""Exploratory storage check. Replays the exploratory measurement at 954c322.

    python3 -m bcip.storage

This compresses the existing BCP1 byte stream, not MRI scans. The 8-byte
stream header is retained. The payload is transposed so that bytes of the
same position within the 20-byte site records are adjacent before zlib.
The transform needs only the public record layout. Every decoded stream
is checked for byte equality. The output sizes include the zlib wrapper.
This post-hoc check is separate from the pilot's raw record budget.
"""
import zlib
from statistics import median

from .codec import HEADER, SITE, encode
from .experiment import measure
from .geometry import compare, extract
from .phantoms import MASK, CENTRES, CONDITIONS
from .sensitivity import PLACEMENTS, DRAWS, STRENGTH, observation, perturbation


def pack(blob):
    payload = blob[HEADER.size:]
    planes = b''.join(payload[k::SITE.size] for k in range(SITE.size))
    return blob[:HEADER.size] + zlib.compress(planes, 6)


def unpack(blob):
    tag, count = HEADER.unpack_from(blob)
    if tag != b'BCP1':
        raise ValueError("Invalid BCP1 header")
    planes = zlib.decompress(blob[HEADER.size:])
    if len(planes) != count * SITE.size:
        raise ValueError("Wrong length")
    payload = bytearray(len(planes))
    for k in range(SITE.size):
        payload[k::SITE.size] = planes[k*count:(k+1)*count]
    return blob[:HEADER.size] + payload


def pilot():
    for index in range(len(CENTRES)):
        for cond in CONDITIONS:
            yield measure(index, cond)[2]


def follow_up():
    reference = extract(observation(0, 'null', {})[0], MASK)
    for i in range(len(PLACEMENTS) * DRAWS):
        for strength in STRENGTH:
            image, _ = observation(i // DRAWS, strength, perturbation(i))
            yield compare(reference, extract(image, MASK))


def main():
    print('zlib,level,experiment,method,trials,raw_bytes,lossless_min,lossless_median,lossless_max')
    for label, generator in [('pilot', pilot), ('follow_up', follow_up)]:
        sizes = {'full': [], 'directed': []}
        for field in generator():
            for method in sizes:
                n = len(field) if method == 'full' else 64
                blob = encode(field, method, n)
                compressed = pack(blob)
                if unpack(compressed) != blob:
                    raise RuntimeError('Failed lossless round-trip')
                sizes[method].append(len(compressed))
        for method, vals in sizes.items():
            raw = HEADER.size + (len(MASK) if method == 'full' else 64) * SITE.size
            print(zlib.ZLIB_RUNTIME_VERSION, 6, label, method, len(vals), raw,
                  min(vals), median(vals), max(vals), sep=',')


if __name__ == '__main__':
    main()
