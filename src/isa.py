"""Instruction layouts for variant 22."""
LAYOUTS = {'LOAD': (4, (7, 15)), 'READ': (6, (7, 7, 13)),
           'WRITE': (2, (7, 7, 13)), 'POPCNT': (0, (7, 18))}
OP_BITS = 3
WORD_BYTES = 4
REG_COUNT = 128
MEM_SIZE = 1 << 18
