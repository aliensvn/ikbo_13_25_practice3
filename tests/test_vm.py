"""Specification and integration tests."""
import sys
import unittest
from pathlib import Path
import tempfile
import xml.etree.ElementTree as et

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from assembler import parse, encode
from interpreter import Machine, decode


def commands(name):
    """Load example instructions."""
    return parse((ROOT / 'examples' / (name + '.json')).read_text())


def run_example(name):
    """Assemble and execute an example."""
    vm = Machine(b''.join(map(encode, commands(name))))
    vm.run()
    return vm


class VmTests(unittest.TestCase):
    """Verify encoding, execution and dump output."""

    def test_spec(self):
        expected = ['e4680c00', 'be3c8503', '1a8c5d02', '08b20c00']
        self.assertEqual([encode(c).hex() for c in commands('spec')],
                         expected)
        for command in commands('spec'):
            self.assertEqual(decode(int.from_bytes(encode(command),
                                                  'little')), list(command))

    def test_copy(self):
        vm = run_example('copy')
        self.assertEqual(vm.memory[200:203], [12, 25, 37])

    def test_alu(self):
        self.assertEqual(run_example('alu').memory[200], 4)

    def test_vectors(self):
        expected = [[0, 1, 1, 2, 3, 4, 8], [1, 1, 5, 3, 6, 7, 10],
                    [2, 2, 3, 4, 4, 1, 15]]
        for index, values in enumerate(expected, 1):
            vm = run_example(f'vector{index}')
            self.assertEqual(vm.memory[200:207], values)

    def test_xml(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'dump.xml'
            run_example('vector1').dump(path, 200, 206)
            self.assertEqual(len(et.parse(path).getroot()), 7)
