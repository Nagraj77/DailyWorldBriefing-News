"""Schedule free editions without letting realtime replace daily/weekly files."""
import argparse
import datetime as dt
import json
from pathlib import Path
from backend import generate


def due_editions(now, folder):
    today = now.date()
    sunday = today - dt.timedelta(days=(today.weekday()+1)%7)
    def edition_date(name):
        try:
            return json.loads((folder/name).read_text(encoding='utf-8')).get('edition_date', '')
        except (OSError, ValueError):
            return ''
    due = []
    if now.hour >= 8 and edition_date('latest.json') != today.isoformat():
        due.append('daily')
    if (today != sunday or now.hour >= 9) and edition_date('weekly.json') < sunday.isoformat():
        due.append('weekly')
    return due


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kind', choices=['auto','all','daily','weekly','realtime'], default='auto')
    parser.add_argument('--output-dir', default='feed')
    args = parser.parse_args()
    folder = Path(args.output_dir)
    kinds = ['realtime'] + due_editions(generate.now_ist(), folder) if args.kind == 'auto' else (['realtime','daily','weekly'] if args.kind == 'all' else [args.kind])
    errors = []
    for kind in kinds:
        try:
            if kind == 'realtime':
                generate.write_realtime(folder)
            else:
                generate.write_feed(kind, folder)
        except Exception as exc:
            errors.append(kind)
            print(f'::error::{kind} generation failed: {exc}')
    return int(bool(errors))

if __name__ == '__main__':
    raise SystemExit(main())
