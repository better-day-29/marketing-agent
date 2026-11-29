"""Per-user brand storage. Never package the data directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import unicodedata
import studio


def data_root():
    base = Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'.local/share')))
    return base/'MarketingStudio/brands'


def brand_root(name, create=False, currency='VND'):
    clean = unicodedata.normalize('NFKC', name).strip()
    if not clean or len(clean) > 120 or any(ord(c) < 32 for c in clean):
        raise ValueError('Ten thuong hieu khong hop le')
    base = data_root().resolve()
    folder = base/hashlib.sha256(clean.casefold().encode()).hexdigest()[:24]
    if not folder.resolve().is_relative_to(base):
        raise ValueError('Unsafe brand directory')
    if create:
        studio.currency_code(currency)
        folder.mkdir(parents=True, exist_ok=True)
        if not (folder/'.marketing-studio/brand.json').exists():
            studio.init_brand(folder, clean, currency)
    if not folder.is_dir():
        raise ValueError('Thuong hieu chua duoc tao')
    studio.read_brand(folder)
    return folder


def list_brands():
    base = data_root()
    if not base.exists():
        return []
    result = []
    for folder in sorted(base.iterdir()):
        if folder.is_dir() and not folder.is_symlink():
            try:
                profile = studio.read_brand(folder)
                result.append({'brand': profile['brand_name'], 'root': str(folder.resolve())})
            except (ValueError, OSError):
                continue
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['list', 'create', 'resolve'])
    parser.add_argument('--name')
    parser.add_argument('--currency', default='VND')
    args = parser.parse_args()
    if args.command == 'list':
        result = list_brands()
    else:
        if not args.name:
            parser.error('--name required')
        folder = brand_root(args.name, args.command == 'create', args.currency)
        result = {'brand': studio.read_brand(folder)['brand_name'], 'root': str(folder)}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
