# MES Text Extractor

A Python console application to extract text from Circus game .mes script files. This tool converts the original C# CircusEditor into a command-line utility that extracts readable text from .mes files and saves them as plain text files.

## Features

- Extract text from single .mes files or entire directories
- Support for multiple MES file formats (D.S., DC3, EXA, EXS, TPR)
- Automatic text encoding detection (Shift-JIS/CP932)
- Text filtering and cleanup
- Unicode range validation for Japanese and Latin text
- Choice text extraction
- Console-based operation (no GUI required)

## Requirements

- Python 3.6 or higher
- No additional packages required (uses only standard library)

## Installation

### Option 1: Use Pre-built Executable (Recommended)

1. Download the latest release from the [GitHub Releases page](../../releases)
2. Extract the files: `mes_extractor.exe` and `mes_extractor.bat`
3. No Python installation required!
4. Run directly from command line or use the batch file for drag-and-drop functionality

### Option 2: Run Python Script

1. Download the `mes_extractor.py` file
2. Make sure you have Python 3.6+ installed
3. No additional installation required!

### Option 3: Build Your Own Executable

1. Download all source files
2. Run `build.bat` (Windows) or `build.sh` (Linux/Mac)
3. Find the executable in the `dist/` folder

## Usage

### Basic Usage

```bash
# Using Python script:
# Extract text from a single .mes file
python mes_extractor.py script.mes

# Using executable:
# Extract text from a single .mes file
mes_extractor.exe script.mes

# Extract text from a single .mes file to a specific output directory
mes_extractor.exe script.mes output_folder

# Extract text from all .mes files in a directory
mes_extractor.exe scripts_folder

# Extract text from all .mes files in a directory to a specific output directory
mes_extractor.exe scripts_folder output_folder
```

### Examples

```bash
# Process a single file (creates script.txt in the same directory)
mes_extractor.exe script.mes

# Process all .mes files in the current directory
mes_extractor.exe .

# Process all .mes files from 'game_scripts' folder and save to 'extracted_text'
mes_extractor.exe game_scripts extracted_text
```

## Building the Executable

### Windows

1. Install Python 3.6+ if not already installed
2. Open Command Prompt or PowerShell in the project directory
3. Run the build script:

   ```batch
   build.bat
   ```

4. The executable will be created in the `dist/` folder

### Linux/Mac

1. Install Python 3.6+ if not already installed
2. Open terminal in the project directory
3. Make the build script executable:

   ```bash
   chmod +x build.sh
   ```

4. Run the build script:

   ```bash
   ./build.sh
   ```

5. The executable will be created in the `dist/` folder

### Manual Build

If you prefer to build manually:

```bash
# Install PyInstaller
pip install PyInstaller

# Build executable
pyinstaller --onefile --console --name mes_extractor mes_extractor.py
```

## Output Format

The extracted text is saved as UTF-8 encoded .txt files with the following format:

```text
[0000] First extracted text string
[0001] Second extracted text string
[0002] Third extracted text string
...
```

Each line contains:

- A line number in brackets (for reference)
- The extracted text string

## Supported MES Formats

The extractor supports various MES file formats used by different Circus games:

- **D.S. format**: Uses `0x0061` bytecode prefix
- **DC3 format**: Uses `0x0050` and `0x004F` bytecode prefixes
- **EXA format**: Uses `0x004C` bytecode prefix
- **EXS format**: Uses `0x004E` bytecode prefix
- **TPR format**: Uses `0x000003` bytecode prefix
- **Choice text**: Special handling for interactive choice strings

## Technical Details

### Text Processing

1. **Obfuscation**: MES files use byte obfuscation (typically 0x20 subtracted from each byte)
2. **Encoding**: Text is encoded in Shift-JIS (CP932) for Japanese games
3. **Filtering**: Removes formatting codes like `@b` (bold), `@i` (italic), etc.
4. **Validation**: Uses Unicode range checking to filter valid text

### String Detection

The tool automatically detects the best string extraction pattern by:

1. Trying different bytecode patterns
2. Validating extracted strings
3. Selecting the pattern that yields the most valid text

## Testing

To test the extractor, you can create a sample MES file:

```bash
# Create a test file
python create_test_file.py

# Extract text from the test file
python mes_extractor.py sample.mes
```

## Differences from Original C# Version

| Feature | C# Original | Python Version |
|---------|-------------|----------------|
| Interface | GUI (Windows Forms) | Command-line |
| Text editing | Interactive editing | Extract-only |
| File handling | Single file | Single file or batch |
| Output | Modified .mes files | Plain text files |
| Platform | Windows only | Cross-platform |

## Error Handling

The tool handles various error conditions:

- Invalid MES file format
- Corrupted or unreadable files
- Text encoding errors
- Missing input files/directories

Errors are reported with descriptive messages, and the tool continues processing other files when working with directories.

## Limitations

- Extract-only (cannot modify or rebuild MES files)
- May not work with all MES file variants
- Text filtering is based on common patterns and may need adjustment for specific games

## Contributing

If you encounter MES files that don't work properly with this tool, please:

1. Check the console output for error messages
2. Try adjusting the obfuscation value if needed
3. Report issues with sample files (if possible)

## License

This tool is based on the original CircusEditor C# code and is provided for educational and research purposes.

## Original Credits

Based on the CircusEditor by marcussacana, which supports MES script editing for various Circus games.

---

## Original CircusEditor v0.9.4

Can translate Circus Engine .MES Scripts
