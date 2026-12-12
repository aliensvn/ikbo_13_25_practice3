"""Interpreter with unified word-addressed memory."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as et 
from isa import LAYOUTS, OP_BITS, WORD_BYTES, REG_COUNT, MEM_SIZE


def decode(word):
    """Extract opcode and operands from a machine word."""
    opcode = word & ((1 << OP_BITS) - 1)
    widths = next(w for code, w in LAYOUTS.values() if code == opcode)
    values = [opcode]
    shift = OP_BITS
    for width in widths:
        values.append((word >> shift) & ((1 << width) - 1))
        shift += width
    return values


class Machine:
    """Registers and shared instruction/data memory."""

    def __init__(self, binary):
        """Load machine words at the beginning of memory."""
        if len(binary) % WORD_BYTES:
            raise ValueError('Incomplete instruction')
        self.count = len(binary) // WORD_BYTES
        if self.count > MEM_SIZE:
            raise ValueError('Program too large')
        self.memory = [0] * MEM_SIZE
        self.registers = [0] * REG_COUNT
        for index in range(self.count):
            start = index * WORD_BYTES
            self.memory[index] = int.from_bytes(
                binary[start:start + WORD_BYTES], 'little')

    def execute(self, command):
        """Execute a memory or register instruction."""
        opcode, b, c, *rest = command
        reg, mem = self.registers, self.memory
        if opcode == LAYOUTS['LOAD'][0]:
            reg[b] = c
        elif opcode == LAYOUTS['READ'][0]:
            reg[c] = mem[reg[b] + rest[0]]
        elif opcode == LAYOUTS['WRITE'][0]:
            mem[reg[c] + rest[0]] = reg[b]
        elif opcode == LAYOUTS['POPCNT'][0]:
            reg[b] = mem[c].bit_count()
        else:
            raise ValueError('Unsupported instruction')

    def run(self):
        """Fetch, decode and execute each instruction."""
        for pc in range(self.count):
            self.execute(decode(self.memory[pc]))

    def dump(self, path, start, end):
        """Save an inclusive memory range as XML."""
        if not 0 <= start <= end < MEM_SIZE:
            raise ValueError('Invalid memory range')
        root = et.Element('memory')
        for address in range(start, end + 1):
            cell = et.SubElement(root, 'cell', address=str(address))
            cell.text = str(self.memory[address])
        et.indent(root)
        et.ElementTree(root).write(path, encoding='utf-8',
                                   xml_declaration=True)


def main():
    """Run the interpreter CLI."""
    parser = argparse.ArgumentParser()
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = parser.parse_args()
    machine = Machine(args.binary.read_bytes())
    machine.run()
    machine.dump(args.output, args.start, args.end)


if __name__ == '__main__':
    main()
