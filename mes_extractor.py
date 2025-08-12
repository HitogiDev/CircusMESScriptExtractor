#!/usr/bin/env python3
"""
MES Script Text Extractor
A Python console application to extract text from Circus game .mes files.

This tool extracts readable text from .mes script files and saves them as plain text files.
It can process single files or entire directories of .mes files.

Usage:
    python mes_extractor.py <input_file_or_directory> [output_directory]
"""

import os
import sys
import struct
import argparse
from pathlib import Path
from typing import List, Tuple, Optional
import unicodedata


class UnicodeRanges:
    """Unicode range validation for text filtering"""

    # Japanese text ranges
    ALLOWED_RANGES_JAPANESE = [
        (0x3040, 0x309F),  # Hiragana
        (0x30A0, 0x30FF),  # Katakana
        (0x31F0, 0x31FF),  # Katakana Phonetic Extensions
        (0x4E00, 0x9FFF),  # CJK Unified Ideographs
        (0x2000, 0x206F),  # General Punctuation
        (0x3000, 0x303F),  # CJK Symbols and Punctuation
        (0xFF00, 0xFFEF),  # Halfwidth and Fullwidth Forms
    ]

    # Latin text ranges
    ALLOWED_RANGES_LATIN = [
        (0x0020, 0x007F),  # Basic Latin
        (0x0100, 0x017F),  # Latin Extended-A
    ]

    @staticmethod
    def is_unprintable(char: str) -> bool:
        """Check if character is unprintable"""
        category = unicodedata.category(char)
        # Control, Not assigned, Surrogate
        return category in ['Cc', 'Cn', 'Cs']

    @staticmethod
    def is_in_range(char: str, ranges: List[Tuple[int, int]]) -> bool:
        """Check if character is in any of the given ranges"""
        char_code = ord(char)
        return any(start <= char_code <= end for start, end in ranges)


class MesEditor:
    """MES script text extractor"""

    def __init__(self, script_data: bytes, string_filter: bool = True):
        self.script = script_data
        self.filter = string_filter
        self.encoding = 'shift_jis'  # Japanese encoding (CP932)
        self.obfuscation = 0x20  # General games obfuscation byte
        self.offsets: List[int] = []
        self.prefixes: List[str] = []
        self.suffixes: List[str] = []

    def import_strings(self) -> List[str]:
        """Extract all text strings from the MES file"""
        self._find_strings()

        strings = []
        self.prefixes = []
        self.suffixes = []

        # Process each found string offset
        offsets_to_remove = []
        # Create copy to avoid modification during iteration
        for offset in self.offsets[:]:
            try:
                # Read string bytes until null terminator
                buffer = []
                pos = offset
                while pos < len(self.script) and self.script[pos] != 0x00:
                    byte_val = self.script[pos]
                    # Deobfuscate the byte
                    deobfuscated = (byte_val + self.obfuscation) & 0xFF
                    buffer.append(deobfuscated)
                    pos += 1

                if not buffer:
                    offsets_to_remove.append(offset)
                    continue

                # Convert to string
                string_data = bytes(buffer).decode(
                    self.encoding, errors='ignore')

                # Filter out invalid strings
                if not string_data.strip() or '_' in string_data or '�' in string_data:
                    offsets_to_remove.append(offset)
                    continue

                # Extract prefix (leading special characters)
                original = string_data
                trimmed = string_data.lstrip('$')
                prefix = original[:len(original) - len(trimmed)]

                # Extract suffix (trailing special characters)
                # Also remove full-width space
                trimmed = string_data.rstrip('$　')
                suffix = original[len(trimmed):]

                # Clean the main text
                if self.obfuscation >= 0x20:
                    string_data = string_data.strip('$　').replace('$', ' ')

                # Apply text filtering if enabled
                if self.filter:
                    string_data = self._apply_text_filters(string_data, prefix)
                    prefix = self._extract_control_codes(string_data, prefix)
                    string_data = self._remove_control_codes(string_data)

                strings.append(string_data)
                self.prefixes.append(prefix)
                self.suffixes.append(suffix)

            except (UnicodeDecodeError, IndexError):
                offsets_to_remove.append(offset)
                continue

        # Remove invalid offsets
        for offset in offsets_to_remove:
            self.offsets.remove(offset)

        return strings

    def _apply_text_filters(self, text: str, prefix: str) -> str:
        """Apply text formatting filters"""
        # Remove common formatting codes
        text = text.replace("@-", "")  # underlined
        text = text.replace("@i", "")  # italic
        text = text.replace("@b", "")  # bold
        return text

    def _extract_control_codes(self, text: str, prefix: str) -> str:
        """Extract control codes from beginning of text"""
        while text.startswith("@"):
            length = 1
            # Find the end of the control code
            while length < len(text) and not text[length].isdigit():
                length += 1
            while length < len(text) and text[length].isdigit():
                length += 1

            prefix += text[:length]
            text = text[length:]

        return prefix

    def _remove_control_codes(self, text: str) -> str:
        """Remove control codes from end of text"""
        while text.endswith("#h"):
            text = text[:-2]
        return text

    def _find_strings(self):
        """Find all string offsets in the MES file"""
        self.offsets = []

        # Get bytecode start position
        if len(self.script) < 4:
            raise ValueError("Invalid MES file: too small")

        bytecode_start = struct.unpack('<I', self.script[:4])[0] * 4
        if bytecode_start >= len(self.script):
            raise ValueError("Invalid MES file: invalid bytecode start")

        # Try different string search patterns based on game type
        patterns = [
            # D.S. pattern
            (b'\x00\x61', 2),
            # DC3 pattern - strings
            (b'\x00\x50', 2),
            # DC3 pattern - names
            (b'\x00\x4F', 2),
            # EXA pattern
            (b'\x00\x4C', 2),
            # EXS pattern
            (b'\x00\x4E', 2),
            # TPR pattern
            (b'\x00\x00\x03', 5),
        ]

        best_offsets = []
        best_count = 0

        for pattern, skip_bytes in patterns:
            offsets = []

            # Search for pattern
            for i in range(bytecode_start, len(self.script) - len(pattern)):
                if self.script[i:i+len(pattern)] == pattern:
                    offset = i + skip_bytes
                    if offset < len(self.script) and self._is_valid_string(offset):
                        offsets.append(offset)

            # Keep the pattern that finds the most valid strings
            if len(offsets) > best_count:
                best_count = len(offsets)
                best_offsets = offsets

        # Search for choice strings (special pattern)
        choice_pattern = b'\x08\x01\x00\x53'
        for i in range(bytecode_start, len(self.script) - len(choice_pattern)):
            if self.script[i:i+len(choice_pattern)] == choice_pattern:
                pos = i + len(choice_pattern) - 1  # Position at 0x53

                while pos < len(self.script) and self.script[pos] == 0x53:
                    # Skip label name
                    while pos < len(self.script) and self.script[pos] != 0x00:
                        pos += 1
                    pos += 1  # Skip null terminator

                    # Check for choice text prefix
                    if pos < len(self.script) and self.script[pos] == 0x62:
                        pos += 1
                        if self._is_valid_string(pos):
                            best_offsets.append(pos)

                        # Skip choice text
                        while pos < len(self.script) and self.script[pos] != 0x00:
                            pos += 1
                        pos += 1  # Skip null terminator

        # Remove duplicates and sort
        self.offsets = sorted(list(set(best_offsets)))

    def _is_valid_string(self, offset: int) -> bool:
        """Check if the string at offset is valid"""
        if offset >= len(self.script):
            return False

        # Read string
        buffer = []
        pos = offset
        while pos < len(self.script) and self.script[pos] != 0x00:
            byte_val = (self.script[pos] + self.obfuscation) & 0xFF
            buffer.append(byte_val)
            pos += 1

        if len(buffer) < 2:  # String too short
            return False

        try:
            # Try to decode as string
            text = bytes(buffer).decode(self.encoding, errors='strict')

            # Check for unprintable characters
            for char in text:
                if UnicodeRanges.is_unprintable(char):
                    return False

            # Check if it contains mostly valid characters
            japanese_chars = sum(1 for c in text if UnicodeRanges.is_in_range(
                c, UnicodeRanges.ALLOWED_RANGES_JAPANESE))
            latin_chars = sum(1 for c in text if UnicodeRanges.is_in_range(
                c, UnicodeRanges.ALLOWED_RANGES_LATIN))

            # Must be mostly Japanese or mostly Latin
            total_chars = len(text)
            if japanese_chars >= total_chars * 0.7 or latin_chars >= total_chars * 0.7:
                return True

            return False

        except UnicodeDecodeError:
            return False


def process_mes_file(input_path: Path, output_dir: Path) -> bool:
    """Process a single MES file and extract text to a .txt file"""
    try:
        print(f"Processing: {input_path}")

        # Read MES file
        with open(input_path, 'rb') as f:
            script_data = f.read()

        # Extract strings
        editor = MesEditor(script_data)
        strings = editor.import_strings()

        if not strings:
            print(f"  No text found in {input_path}")
            return False

        # Create output filename
        output_filename = input_path.stem + '.txt'
        output_path = output_dir / output_filename

        # Write extracted text
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, text in enumerate(strings):
                # Write with line numbers for reference
                f.write(f"[{i:04d}] {text}\n")

        print(f"  Extracted {len(strings)} text strings to: {output_path}")
        return True

    except Exception as e:
        print(f"  Error processing {input_path}: {e}")
        return False


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Extract text from Circus game .mes script files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python mes_extractor.py script.mes
  python mes_extractor.py script.mes output_folder
  python mes_extractor.py scripts_folder
  python mes_extractor.py scripts_folder output_folder
        """
    )

    parser.add_argument(
        'input', help='Input .mes file or directory containing .mes files')
    parser.add_argument('output', nargs='?',
                        help='Output directory (default: same as input)')

    args = parser.parse_args()

    # Validate input
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input path '{input_path}' does not exist")
        return 1

    # Determine output directory
    if args.output:
        output_dir = Path(args.output)
    else:
        if input_path.is_file():
            output_dir = input_path.parent
        else:
            output_dir = input_path

    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Process files
    processed_count = 0
    success_count = 0

    if input_path.is_file():
        if input_path.suffix.lower() == '.mes':
            processed_count = 1
            if process_mes_file(input_path, output_dir):
                success_count = 1
        else:
            print(f"Error: '{input_path}' is not a .mes file")
            return 1
    else:
        # Process directory
        mes_files = list(input_path.glob('*.mes'))
        if not mes_files:
            print(f"No .mes files found in '{input_path}'")
            return 1

        for mes_file in mes_files:
            processed_count += 1
            if process_mes_file(mes_file, output_dir):
                success_count += 1

    print(
        f"\nCompleted: {success_count}/{processed_count} files processed successfully")
    return 0 if success_count > 0 else 1


if __name__ == '__main__':
    sys.exit(main())
