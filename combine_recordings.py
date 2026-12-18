"""Combine the ZIP files people send from Wakhi Voice into one dataset.

Usage (on your computer or in a Kaggle cell):
    python combine_recordings.py  INPUT_FOLDER  OUTPUT_FOLDER

INPUT_FOLDER  : a folder with all the wakhi_voice_*.zip files you received
OUTPUT_FOLDER : a new folder. You get:
    clips/<speaker>_<sentence>.wav   all clips (mono, 24 kHz, 16-bit)
    metadata.tsv                     id, audio_path, text, text_cv, duration_sec, speaker, quality
    speakers.tsv                     one row per speaker (age, gender, area, consent)
    reported_sentences.tsv           sentences people marked as wrong or hard

Clips marked "loud" (clipping) are left out by default. Add --keep-all to keep them.
If the same speaker sends a sentence twice, the newest ZIP wins.
"""
import csv, io, json, sys, zipfile
from pathlib import Path


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keep_all = '--keep-all' in sys.argv
    if len(args) != 2:
        print(__doc__); sys.exit(1)
    src, out = Path(args[0]), Path(args[1])
    (out / 'clips').mkdir(parents=True, exist_ok=True)

    rows, speakers, reports, skipped = {}, {}, [], 0
    zips = sorted(src.glob('*.zip'), key=lambda p: p.stat().st_mtime)
    for zp in zips:
        with zipfile.ZipFile(zp) as z:
            names = set(z.namelist())
            if 'metadata.tsv' not in names:
                print('skip (not a Wakhi Voice file):', zp.name); continue
            info = json.loads(z.read('speaker.json')) if 'speaker.json' in names else {}
            if info.get('speaker_code'):
                p, c = info.get('profile', {}), info.get('consent', {})
                speakers[info['speaker_code']] = {
                    'speaker': info['speaker_code'], 'age': p.get('age', ''), 'gender': p.get('gender', ''),
                    'area': p.get('area', ''), 'consent_use': c.get('use', ''), 'consent_public': c.get('public', ''),
                    'consent_at': c.get('at', ''), 'source_zip': zp.name}
            meta = csv.DictReader(io.StringIO(z.read('metadata.tsv').decode('utf-8')), delimiter='\t')
            for r in meta:
                if not keep_all and 'loud' in r.get('quality', ''):
                    skipped += 1; continue
                if r['audio_path'] not in names:
                    continue
                (out / r['audio_path']).write_bytes(z.read(r['audio_path']))
                rows[r['id']] = {'id': r['id'], 'audio_path': r['audio_path'], 'text': r['sentence'],
                                 'text_cv': r.get('sentence_cv', ''), 'duration_sec': r.get('duration_sec', ''),
                                 'speaker': r.get('speaker', ''), 'quality': r.get('quality', '')}
            if 'reported_sentences.tsv' in names:
                rep = csv.DictReader(io.StringIO(z.read('reported_sentences.tsv').decode('utf-8')), delimiter='\t')
                reports += [dict(r, speaker=info.get('speaker_code', '')) for r in rep]

    def write(name, data, cols):
        with open(out / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', extrasaction='ignore')
            w.writeheader(); w.writerows(data)

    write('metadata.tsv', rows.values(), ['id', 'audio_path', 'text', 'text_cv', 'duration_sec', 'speaker', 'quality'])
    write('speakers.tsv', speakers.values(), ['speaker', 'age', 'gender', 'area', 'consent_use', 'consent_public', 'consent_at', 'source_zip'])
    write('reported_sentences.tsv', reports, ['sentence_id', 'reason', 'sentence', 'sentence_cv', 'speaker'])

    mins = sum(float(r['duration_sec'] or 0) for r in rows.values()) / 60
    print(f'{len(zips)} zip files, {len(speakers)} speakers, {len(rows)} clips, {mins:.1f} minutes')
    if skipped:
        print(f'{skipped} clips left out because they were too loud (use --keep-all to keep them)')
    print('saved to', out)


if __name__ == '__main__':
    main()
