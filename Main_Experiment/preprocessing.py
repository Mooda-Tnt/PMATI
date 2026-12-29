import json
import re
import sys
from pathlib import Path

LIMIT = 60
MARKER = '[STACK TRACE TRUNCATED]'

# Anchor at the start to avoid treating prose that mentions a method as a trace.
START = re.compile(
    r'^(?:(?:\[[^\]]+\]|@\w+|\d{4}-\d\d-\d\d [\d:.]+|keycloak_1\s*\||'
    r'\d+|\d\d:\d\d:\d\d,\d+ ERROR|WARNING: CORE\d+: stderr:|keycloak-[\w-]+)\s*)*'
    r'at(?:\s+|$)'
)

PYTHON = re.compile(r'^File "[^"]+", line \d+(?:, in .*)?$')
METHOD = re.compile(r'^[\w.$<>/+\x60:@&;\[\]-]+\(')
FRAGMENT = re.compile(r'^[\w.$<>/+\x60:@&;()\[\]~-]+$')
DELIMITER = re.compile(r'\{(?:code(?::[^}]*)?|noformat)\}', re.I)

BARE = re.compile(
    r'[\w.$<>/]+\.[\w$<>]+\([^()]+\.(?:java|scala|kt|groovy):\d+\)'
)


def trace_lines(lines):
    """Yield indexes, once per physical line, across all traces in input order."""
    i = 0

    while i < len(lines):
        text = lines[i].strip()

        if BARE.fullmatch(text) or (text == 'at' and i + 1 < len(lines) and
                (START.match(lines[i+1].strip()) or lines[i+1].strip() == MARKER)):
            yield i
            i += 1
            continue

        if PYTHON.fullmatch(text):
            yield i

            # Python displays the source statement on a more indented line.
            indent = len(lines[i]) - len(lines[i].lstrip())
            i += 1

            if i < len(lines) and lines[i].strip() and (
                len(lines[i]) - len(lines[i].lstrip()) > indent
            ) and not PYTHON.fullmatch(lines[i].strip()) and not DELIMITER.search(lines[i]):
                yield i
                i += 1

            continue

        start = START.match(text.removeprefix('{{').lstrip())

        if not start:
            i += 1
            continue

        body = text.removeprefix('{{').lstrip()[start.end():]
        end = i

        # A standalone "at", method name and source location may span lines.
        # Use adjacent fragments only for recognition. Each still counts separately.
        while ')' not in body and end + 1 < len(lines):
            part = lines[end + 1].strip()

            if not FRAGMENT.fullmatch(part) or part == 'at':
                break

            body += part
            end += 1

        if METHOD.match(body) and ('.' in body or ')' in body):
            yield from range(i, end + 1)
            i = end + 1
        else:
            i += 1


def trim(description):
    lines = description.splitlines(keepends=True)

    for number, index in enumerate(trace_lines(lines), 1):
        if number <= LIMIT:
            continue

        line = lines[index]
        ending = line[len(line.rstrip('\r\n')):]

        # Preserve Jira block boundaries even when attached to a removed line.
        keep = ''.join(DELIMITER.findall(line))

        if line.strip().startswith('{{'):
            keep = '{{' + keep

        if line.strip().endswith('}}'):
            keep += '}}'

        if number == LIMIT + 1:
            keep = MARKER + keep

        lines[index] = keep + ending if keep else ''

    return ''.join(lines)


def main():
    source, destination = map(Path, sys.argv[1:])

    issues = json.loads(source.read_text(encoding='utf-8-sig'))

    for issue in issues:
        if issue.get('description'):
            issue['description'] = trim(issue['description'])

    destination.write_text(
        json.dumps(issues, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )


if __name__ == '__main__':
    main()
