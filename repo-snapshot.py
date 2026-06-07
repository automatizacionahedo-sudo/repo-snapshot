#!/usr/bin/env python3
"""
RepoSnapshot v1.0
Generate a clean, formatted snapshot of any code repository
as a single text file for AI assistants.
"""

import os
import sys
import fnmatch
import argparse
import mimetypes
from datetime import datetime
from pathlib import Path

TEXT_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.c', '.cpp', '.h', '.hpp',
    '.cs', '.go', '.rs', '.rb', '.php', '.swift', '.kt', '.scala', '.dart',
    '.sh', '.bash', '.zsh', '.ps1', '.bat', '.cmd',
    '.html', '.css', '.scss', '.less', '.sass', '.vue', '.svelte',
    '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
    '.md', '.mdx', '.rst', '.txt', '.log',
    '.sql', '.graphql', '.gql',
    '.dockerfile', '.makefile', '.gradle', '.maven',
    '.env', '.env.example', '.gitignore', '.gitattributes',
    '.npmrc', '.yarnrc', '.eslintrc', '.prettierrc', '.babelrc',
    '.editorconfig', '.terraform', '.tf',
}

BINARY_EXTENSIONS = {
    '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.ico', '.svg',
    '.woff', '.woff2', '.ttf', '.eot',
    '.zip', '.tar', '.gz', '.bz2', '.xz', '.7z', '.rar',
    '.exe', '.dll', '.so', '.dylib', '.bin',
    '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
    '.mp3', '.mp4', '.avi', '.mov', '.wav', '.flac',
    '.o', '.a', '.lib', '.obj',
    '.pyc', '.pyo', '.pyd',
    '.ttf', '.otf',
    '.ico', '.icns',
}

IGNORE_PATTERNS = [
    '.git', '__pycache__', 'node_modules', '.venv', 'venv',
    '.env', '.tox', '.eggs', 'dist', 'build', '.next',
    '.nuxt', '.cache', '.parcel-cache', '.yarn', '.pytest_cache',
    'target', 'bin', 'obj', 'vendor', '.bundle',
    '.gitlab', '.svn', '.hg', 'CVS',
    '*.pyc', '*.pyo', '*.pyd', '.Python',
    '*.so', '*.dylib', '*.dll', '*.lib', '*.dSYM',
    '*.egg', '*.egg-info',
    '.DS_Store', 'Thumbs.db',
    '*.log', 'npm-debug.log*',
    '*.swp', '*.swo', '*~',
]

def should_ignore(rel_path: str, ignore_patterns: list) -> bool:
    parts = rel_path.replace('\\', '/').split('/')
    for pattern in ignore_patterns:
        if pattern.startswith('*.'):
            if fnmatch.fnmatch(rel_path, pattern):
                return True
        else:
            if pattern in parts:
                return True
            if any(fnmatch.fnmatch(part, pattern) for part in parts):
                return True
    return False

def collect_files(root_dir: Path, ignore_patterns: list, extensions: set = None, max_size_mb: int = 1):
    files = []
    max_bytes = max_size_mb * 1024 * 1024
    for dirpath, dirnames, filenames in os.walk(root_dir):
        rel_dir = os.path.relpath(dirpath, root_dir)
        if rel_dir == '.':
            rel_dir = ''
        dirnames[:] = [d for d in dirnames if not should_ignore(os.path.join(rel_dir, d), ignore_patterns)]
        for f in filenames:
            rel_path = os.path.join(rel_dir, f) if rel_dir else f
            if should_ignore(rel_path, ignore_patterns):
                continue
            full_path = os.path.join(dirpath, f)
            try:
                size = os.path.getsize(full_path)
            except OSError:
                continue
            if size > max_bytes:
                continue
            _, ext = os.path.splitext(f)
            if ext.lower() in BINARY_EXTENSIONS:
                continue
            if extensions and ext.lower() not in extensions:
                continue
            files.append((rel_path, full_path))
    files.sort(key=lambda x: x[0])
    return files

def read_file(path: str) -> str:
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    except Exception as e:
        return f"[Error reading file: {e}]"

def generate_snapshot(root_dir: Path, files: list, include_tree: bool = True):
    parts = []
    parts.append(f"# RepoSnapshot")
    parts.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    parts.append(f"Repository: {root_dir.resolve()}")
    parts.append(f"Files: {len(files)}")
    parts.append("")
    if include_tree:
        parts.append("## Directory Structure")
        parts.append("```")
        tree_lines = []
        for rel_path, _ in files:
            depth = rel_path.replace('\\', '/').count('/')
            indent = "  " * depth
            name = os.path.basename(rel_path)
            tree_lines.append(f"{indent}{name}")
        parts.append("\n".join(tree_lines))
        parts.append("```")
        parts.append("")
    parts.append("## File Contents")
    parts.append("")
    for rel_path, full_path in files:
        parts.append(f"{'='*72}")
        parts.append(f"File: {rel_path}")
        parts.append(f"{'='*72}")
        content = read_file(full_path)
        parts.append(content)
        parts.append("")
    return "\n".join(parts)

def main():
    parser = argparse.ArgumentParser(
        description='RepoSnapshot - Generate a clean repository snapshot for AI assistants',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  repo-snapshot                    # Snapshot current directory
  repo-snapshot /path/to/project   # Snapshot specific directory
  repo-snapshot -o snapshot.txt    # Save to file
  repo-snapshot -e .py,.js,.ts     # Only include specific extensions
  repo-snapshot --max-size 5       # Max file size in MB
  repo-snapshot --no-tree          # Skip directory tree
        """
    )
    parser.add_argument('directory', nargs='?', default='.',
                        help='Root directory to scan (default: current dir)')
    parser.add_argument('-o', '--output', help='Output file (default: stdout)')
    parser.add_argument('-e', '--extensions', help='Comma-separated extensions to include (e.g., .py,.js,.ts)')
    parser.add_argument('--max-size', type=int, default=1,
                        help='Maximum file size in MB (default: 1)')
    parser.add_argument('--no-tree', action='store_true',
                        help='Skip directory tree output')
    parser.add_argument('--version', action='version', version='RepoSnapshot v1.0')

    args = parser.parse_args()
    root_dir = Path(args.directory).resolve()
    if not root_dir.is_dir():
        print(f"Error: '{root_dir}' is not a valid directory", file=sys.stderr)
        sys.exit(1)

    extensions = set()
    if args.extensions:
        extensions = {f'.{e.strip().lstrip(".").lower()}' for e in args.extensions.split(',')}

    print(f"Scanning {root_dir}...", file=sys.stderr)
    files = collect_files(root_dir, IGNORE_PATTERNS, extensions, args.max_size)
    print(f"Found {len(files)} files", file=sys.stderr)

    snapshot = generate_snapshot(root_dir, files, include_tree=not args.no_tree)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(snapshot)
        size_kb = len(snapshot.encode('utf-8')) / 1024
        print(f"Snapshot written to {args.output} ({size_kb:.1f} KB)", file=sys.stderr)
    else:
        print(snapshot)

if __name__ == '__main__':
    main()
