#!/usr/bin/env python3
"""Localized, deterministic asset staging. Never changes gameplay or approved sources."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import wave
from PIL import Image, ImageOps
from sff_rgba import write_sff


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resource(base, entry):
    """Resolve only local, hash-pinned resources with explicit provenance."""
    for key in ('author', 'license', 'source', 'sha256'):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError('Missing provenance: '+key)
    path = (base / entry['file']).resolve()
    if not path.is_relative_to(base.resolve()) or digest(path) != entry['sha256']:
        raise ValueError('Unsafe path or SHA256 mismatch')
    return path


def rgba(base, entry, size=None):
    path = resource(base, entry)
    with Image.open(path) as im:
        if im.format != 'PNG' or im.mode != 'RGBA' or (size and im.size != tuple(size)):
            raise ValueError('Expected RGBA PNG with contracted dimensions')
        im.load()
        if not im.getchannel('A').getbbox():
            raise ValueError('Empty artwork')
        return im.copy()


def load(path):
    spec = json.loads(path.read_text())
    if spec.get('version') != 1:
        raise ValueError('Expected manifest version 1')
    return spec


def portraits(path, catalog):
    result = {}
    ids = {c['id'] for c in catalog}
    for e in load(path)['portraits']:
        if e['id'] not in ids or e['id'] in result or e.get('embedded_numbers') is not False:
            raise ValueError('Unknown/duplicate ID or unconfirmed number-free artwork')
        result[e['id']] = rgba(path.parent, e, (384, 384))
    return result


def portrait_variants(image):
    # Contain the entire square canvas; never crop the approved framing.
    return {name: ImageOps.contain(image, (size, size), Image.LANCZOS)
            for name, size in (('grid', 48), ('large', 96), ('vs', 96))}


def stage(path, output):
    spec = load(path)
    if spec['resolution'] != [320, 240] or not 1 <= len(spec['layers']) <= 16:
        raise ValueError('Expected localcoord 320x240 and 1..16 layers')
    sprites, blocks = [], []
    for i, e in enumerate(spec['layers']):
        im = rgba(path.parent, e)
        if not (1 <= im.width <= 2048 and 1 <= im.height <= 1024):
            raise ValueError('Layer too large')
        origin, start, delta = e['origin'], e['start'], e['parallax']
        for pair in (origin, start, delta):
            if len(pair) != 2 or any(type(v) not in (int, float) or not math.isfinite(v) or abs(v) > 4096 for v in pair):
                raise ValueError('Invalid layer coordinates')
        if any(type(v) is not int for v in origin) or not 0 <= origin[0] <= im.width or not 0 <= origin[1] <= im.height:
            raise ValueError('Invalid layer origin')
        if any(v < 0 or v > 2 for v in delta):
            raise ValueError('Invalid parallax delta')
        sprites.append(((0, i), tuple(origin), im))
        blocks.append(f'[BG layer{i}]\ntype = normal\nspriteno = 0,{i}\nstart = {start[0]},{start[1]}\ndelta = {delta[0]},{delta[1]}\nmask = 1\n')
    # Preserve proven camera, floor zoffset, player spawn, bounds and shadows.
    root = Path(__file__).resolve().parents[1]
    base = (root/'assets-source/obsidian.def').read_text().split('[BGdef]')[0]
    output.mkdir(parents=True, exist_ok=False)
    write_sff(output/'external.sff', sprites)
    (output/'external.def').write_text(base+'[BGdef]\nspr = external.sff\ndebugbg = 0\n'+ '\n'.join(blocks))
    (output/'manifest.json').write_text(json.dumps(spec, indent=2)+'\n')


def goku(path, output, root):
    spec = load(path)
    if spec.get('fighter') != 'goku' or spec.get('facing') != 'right':
        raise ValueError('Pilot is right-facing Goku only')
    rgba(path.parent, spec['model_sheet'])
    base = json.loads((root/'assets-source/sprites/goku/manifest.json').read_text())
    from air_geometry import frames
    air = (root/'engine/chars/goku/kfm.air').read_text()
    actions = {0: 'idle', 20: 'walk_forward', 21: 'walk_back', 200: 'basic_attack'}
    allowed = {}
    for _, action, values, flags, boxes in frames(air):
        if action in actions:
            allowed[tuple(values[:2])] = actions[action]
    images, seen, feet = [], set(), {}
    for e in spec['frames']:
        key = tuple(e['sprite'])
        if key in seen or key not in allowed or e['action'] != allowed[key] or e['origin'] != [160, 240]:
            raise ValueError('Unknown/duplicate pilot binding, action or origin')
        seen.add(key)
        im = rgba(path.parent, e, (320, 320))
        bounds = im.getchannel('A').getbbox()
        if bounds[0] == 0 or bounds[1] == 0 or bounds[2] == 320 or bounds[3] == 320:
            raise ValueError('Artwork touches canvas edge')
        # Foot/contact metadata is explicit: attacks may lift a foot.
        if e.get('foot_y') != 240 or abs(bounds[3]-240) > 3:
            raise ValueError('Foot alignment exceeds 3px')
        feet.setdefault(e['action'], []).append(bounds)
        images.append((key, im, e))
    if set(feet) != set(actions.values()):
        raise ValueError('Provide idle, both walks and one basic attack')
    for bounds in feet.values():
        if max(b[3] for b in bounds)-min(b[3] for b in bounds) > 3 or max(b[1] for b in bounds)-min(b[1] for b in bounds) > 24:
            raise ValueError('Sequence discontinuity; review alignment/scale')
    # Stage a complete source tree for isolated build, without touching live Goku.
    import shutil
    if output.exists():
        raise FileExistsError(output)
    shutil.copytree(root/'assets-source/sprites/goku', output)
    index = {tuple(e['sprite']): e for e in base['frames']}
    for key, im, e in images:
        name = f'imported/{key[0]}-{key[1]}.png'
        dest = output/name
        dest.parent.mkdir(exist_ok=True)
        im.save(dest)
        index[key] = dict(sprite=list(key), file=name, origin=[160,240], sha256=digest(dest),
                          provenance={k:e[k] for k in ('author','source','license','sha256')})
    base['frames'] = [index[k] for k in sorted(index)]
    base['generator'] = 'external-approved-pilot'
    (output/'manifest.json').write_text(json.dumps(base, indent=2)+'\n')
    (output/'pilot-review.json').write_text(json.dumps(spec, indent=2)+'\n')


def audio(path, output):
    """Compile external PCM WAV into a separate native SND; existing banks untouched."""
    import struct
    spec = load(path)
    entries, seen, events = [], set(), set()
    for e in spec['events']:
        if not isinstance(e.get('event'), str) or not e['event'].strip() or e['event'] in events:
            raise ValueError('Missing or duplicate event name')
        events.add(e['event'])
        key = tuple(e['slot'])
        if len(key) != 2 or any(type(v) is not int or not 0 <= v <= 65535 for v in key) or key in seen:
            raise ValueError('Duplicate/invalid SND slot')
        seen.add(key)
        source = resource(path.parent, e)
        if e['format'] != 'wav' or type(e['volume']) not in (int, float) or not 0 <= e['volume'] <= 100:
            raise ValueError('Expected WAV and volume 0..100')
        with wave.open(str(source), 'rb') as wav:
            if wav.getcomptype() != 'NONE' or wav.getsampwidth() not in (1,2,3,4) or wav.getnchannels() not in (1, 2) or not 8000 <= wav.getframerate() <= 48000:
                raise ValueError('Expected PCM8/16/24/32 mono/stereo WAV, 8..48 kHz')
        blob = source.read_bytes()
        if e['volume'] != 100:
            from io import BytesIO
            with wave.open(str(source), 'rb') as wav:
                params = wav.getparams(); samples = wav.readframes(wav.getnframes())
            width = params.sampwidth
            data = bytearray()
            for pos in range(0, len(samples), width):
                sample = int.from_bytes(samples[pos:pos+width], 'little', signed=width != 1)
                bias = 128 if width == 1 else 0
                value = round((sample-bias)*e['volume']/100)+bias
                data.extend(value.to_bytes(width, 'little', signed=width != 1))
            stream = BytesIO()
            with wave.open(stream, 'wb') as wav:
                wav.setparams(params); wav.writeframes(data)
            blob = stream.getvalue()
        entries.append((key, blob))
    if not entries:
        raise ValueError('Empty audio bank')
    output.mkdir(parents=True, exist_ok=False)
    offset, chunks = 24, []
    for i, (key, blob) in enumerate(entries):
        nxt = offset+16+len(blob) if i+1 < len(entries) else 0
        chunks.append(struct.pack('<4I', nxt, len(blob), *key)+blob)
        offset += 16+len(blob)
    (output/'external.snd').write_bytes(b'ElecbyteSnd\0'+bytes((0,1,0,0))+struct.pack('<II',len(entries),24)+b''.join(chunks))
    (output/'events.json').write_text(json.dumps(spec, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['portraits', 'stage', 'goku', 'audio'])
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path, help='New staging directory; never overwrite an approved asset')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.kind == 'portraits':
        images = portraits(args.manifest, json.loads((root/'assets-source/arcade/catalog.json').read_text()))
        args.output.mkdir(parents=True, exist_ok=False)
        spec = load(args.manifest)
        for e in spec['portraits']:
            import shutil
            source = resource(args.manifest.parent, e)
            shutil.copyfile(source, args.output/(e['id']+'.png'))
            e['file'] = e['id']+'.png'
        for identity, image in images.items():
            for variant, result in portrait_variants(image).items():
                result.save(args.output/f'{identity}-{variant}.png')
        (args.output/'manifest.json').write_text(json.dumps(spec, indent=2)+'\n')
    elif args.kind == 'goku':
        goku(args.manifest, args.output, root)
    else:
        globals()[args.kind](args.manifest, args.output)


if __name__ == '__main__':
    main()
