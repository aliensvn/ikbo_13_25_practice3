"""JSON assembler for the educational virtual machine."""
import argparse
import json
from pathlib import Path
from isa import LAYOUTS, OP_BITS, WORD_BYTES


def parse(source):
    """Convert JSON instructions to validated field tuples."""
    result = []
    for item in json.loads(source):
        opcode, widths = LAYOUTS[item['op']]
        args = item['args']
        if len(args) != len(widths):
            raise ValueError('Invalid operand count')
        for value, width in zip(args, widths):
            if type(value) is not int or not 0 <= value < (1 << width):
                raise ValueError('Operand outside field range')
        result.append((opcode, *args))
    return result


def fields(command):
    """Format intermediate fields."""
    return ', '.join(f'{key}={value}' for key, value in
                     zip('ABCD', command))


def main():
    """Run the assembler CLI."""
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    commands = parse(args.source.read_text(encoding='utf-8'))
    if args.test:
        for command in commands:
            print(fields(command))


if __name__ == '__main__':
    main()
