# RepoSnapshot

Generate a clean, formatted snapshot of any code repository as a single text file for AI assistants (Claude, ChatGPT, Gemini, etc.).

## Why?

AI assistants work better when they have full context. Manually copying files is tedious. RepoSnapshot gives you one file with your entire project structure and contents.

## Quick Start

```bash
# Snapshot current directory (prints to terminal)
python repo-snapshot.py

# Save to file
python repo-snapshot.py -o snapshot.txt

# Snapshot a specific project
python repo-snapshot.py /path/to/project -o snapshot.txt
```

Windows: double-click `repo-snapshot.bat` or use:
```bat
repo-snapshot.bat -o snapshot.txt
```

## Examples

```bash
# Only Python and JavaScript files
python repo-snapshot.py -e .py,.js,.ts -o snapshot.txt

# Larger files (up to 5MB)
python repo-snapshot.py --max-size 5 -o snapshot.txt

# Skip directory tree
python repo-snapshot.py --no-tree -o snapshot.txt
```

## Features

- Auto-detects text vs binary files
- Respects .gitignore-style patterns (node_modules, __pycache__, .git, etc.)
- Filters by file extension
- Configurable max file size
- Clean, readable output format
- Cross-platform (Windows, macOS, Linux)

## Requirements

Python 3.6+

## License

MIT

## Support

If you find this tool useful, consider supporting development:

**Pay what you want ($5 suggested):** [FluxA Payment Link](https://walletapi.fluxapay.xyz/paymentlink/pl_Af8m8uZIlOPD_UjyOnQ55iTV)

Your support helps maintain and improve RepoSnapshot!
