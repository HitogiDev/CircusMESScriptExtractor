#!/usr/bin/env python3
"""
Test script for the MES Extractor
This creates a sample MES file for testing purposes.
"""

import struct
import os


def create_sample_mes_file():
    """Create a sample MES file for testing"""

    # Sample Japanese text (obfuscated)
    sample_texts = [
        "こんにちは世界",  # Hello World
        "これはテストです",  # This is a test
        "ゲームを始めます",  # Starting the game
    ]

    # Create a basic MES file structure
    data = bytearray()

    # Header: bytecode start offset (at position 0)
    bytecode_start = 0x20  # Start at offset 32
    data.extend(struct.pack('<I', bytecode_start // 4))

    # Pad to bytecode start
    while len(data) < bytecode_start:
        data.append(0x00)

    # Add string patterns
    obfuscation = 0x20

    for i, text in enumerate(sample_texts):
        # Add string prefix pattern (D.S. style)
        data.extend(b'\x00\x61')

        # Encode and obfuscate the text
        encoded = text.encode('shift_jis')
        obfuscated = bytes((b - obfuscation) & 0xFF for b in encoded)
        data.extend(obfuscated)

        # Add null terminator
        data.append(0x00)

        # Add some padding
        data.extend(b'\x00\x00')

    # Write to file
    with open('sample.mes', 'wb') as f:
        f.write(data)

    print("Created sample.mes file for testing")


if __name__ == '__main__':
    create_sample_mes_file()
    print("\nTo test the extractor, run:")
    print("python mes_extractor.py sample.mes")
