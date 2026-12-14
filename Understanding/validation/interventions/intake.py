"""Offline intake only. No scoring, prediction input or access to private roster files."""
from pathlib import Path
import argparse
import secrets
from reference import allocation, check, digest, read, seal, write

ROOT = Path(__file__).resolve().parent


def lock(records, blind, salt):
    return digest(['3.4-v1', salt, seal(records, blind)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['seal', 'check'])
    parser.add_argument('references', type=Path)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('--expected', help='commitment retained before prediction')
    args = parser.parse_args()
    if args.mode == 'check' and not args.expected:
        parser.error('check requires --expected with the original commitment')
    index = ROOT / 'public.json'
    blind = allocation(read(index if index.exists() else ROOT.parent / 'public.json'))
    records = read(args.references)
    if args.mode == 'seal':
        salt = secrets.token_hex(32)
        value = lock(records, blind, salt)
        write(args.receipt, {'salt': salt, 'commitment': value})
    else:
        receipt = read(args.receipt)
        value = lock(records, blind, receipt['salt'])
        check(value == receipt['commitment'] == args.expected, 'receipt mismatch')
    print('Reference commitment:', value)


if __name__ == '__main__':
    main()
