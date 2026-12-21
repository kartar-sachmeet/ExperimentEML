"""Search the live checkout or refresh its portable source inventory. Standard library only."""
import argparse
import ast
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = "docs/TOOL_INDEX.tsv"
ROUTES = "docs/TOOL_ROUTES.tsv"
LOCAL = "docs/tool_local_paths.txt"
OPTIONAL = {"r1-board", "r1-local", "infinity", "alignment"}
FIELDS = "scope path type selected_symbols module_summary routes aliases backend status sha256 feedback_loop".split()
FEEDBACK = ("closed", "handoff", "manual", "report")
EXT = set(("py lean rs v sv vh svh sh bash cc cpp h hpp c cu cuh ys tcl sby qasm html "
           "js mjs cjs ts tsx xdc yml yaml lpf cir css circom discovery comp toml").split())
PATTERNS = {
    "rs": r'\b(?:fn|struct|enum|trait|mod|type)\s+(\w+)',
    "lean": r"^\s*(?:@\[[^\]]+\]\s*)*(?:(?:private|protected|noncomputable|unsafe|partial)\s+)*(?:namespace|theorem|lemma|def|abbrev|structure|inductive|class|axiom)\s+([\w'.]+)",
    "v": r'^\s*module\s+(\w+)',
    "sh": r'^\s*(?:function\s+)?([\w-]+)\s*\(\s*\)\s*\{',
    "js": r'\b(?:class|function|const|let)\s+(\w+)',
    "c": r'^(?:extern "C"\s+)?(?:[\w*&:<>]+[ \t]+)+([\w:]+)\s*\([^;{}]*\)\s*\{',
    "tcl": r'^\s*proc\s+(\S+)',
}
KINDS = {k: v for v, keys in [('v','sv svh vh'), ('c','cpp cc h hpp cu cuh'),
                               ('js','mjs cjs ts tsx'), ('sh','bash')] for k in keys.split()}


def inventory(root):
    raw = subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],
                                  cwd=root)
    names = set(raw.decode().split('\0')) - {''}
    local = set((root / LOCAL).read_text().splitlines())
    for name in local:
        if '..' in Path(name).parts or not name.startswith(
                ('experiments/lefttosolve/', 'experiments/eml_lm_scaling/local_runs/')):
            raise ValueError(f'Unexpected local path {name}')
    available = {p for p in names | local if (root/p).is_file() and not (root/p).is_symlink()
                 and (root/p).resolve().is_relative_to(root)}
    tracked = set(subprocess.check_output(['git','ls-files','-z'], cwd=root).decode().split('\0'))
    return available, local - names, tracked


def routes(root, available, *, strict=True):
    groups = {}
    members = defaultdict(list)
    with (root / ROUTES).open() as f:
        for row in csv.DictReader(f, delimiter='\t'):
            key = row['route']
            if key in groups or None in row or not all(row.values()):
                raise ValueError(f'Invalid or duplicate route {key}')
            if row.get('feedback_loop') not in FEEDBACK:
                raise ValueError(f'Unknown feedback classification for {key}')
            paths = [p for field in ('implementation','checks','evidence') for p in row[field].split('|')]
            missing = set(paths) - available
            if missing and not (key in OPTIONAL and missing == set(paths)):
                message = f'{key} missing: {sorted(missing)}'
                if strict:
                    raise ValueError(message)
                print('Incomplete route:', message, file=sys.stderr)
            if not missing:
                groups[key] = row
                for p in paths:
                    members[p].append(key)
    return groups, members


def source_info(path, text, kind):
    if kind != 'py':
        pat = PATTERNS.get(KINDS.get(kind, kind))
        names = re.findall(pat, text, re.M) if pat else []
        return kind, ' '.join(dict.fromkeys(names)), '-', []
    try:
        tree = ast.parse(text, filename=path)
    except SyntaxError as e:
        return kind, '', f'parse error at line {e.lineno}', []
    defs = [n.name for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
    if Path(path).name.startswith('test_') or path.endswith('_test.py'):
        kind = 'py:test'
    elif re.search(r'''__name__\s*==\s*['"]__main__['"]''', text):
        kind = 'py:main'
    doc = (ast.get_docstring(tree) or '-').splitlines()[0]
    imports = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports.extend((a.name, n.lineno) for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            prefix = Path(path).parts[:-n.level] if n.level else ()
            base = '.'.join((*prefix, n.module or '')).strip('.')
            imports.append((base, n.lineno))
            imports.extend((f'{base}.{a.name}', n.lineno) for a in n.names)
    return kind, ' '.join(defs), doc, imports


def collect(root=ROOT, *, fast=False, strict=True):
    available, local, tracked = inventory(root)
    groups, members = routes(root, available, strict=strict)
    rows, texts, imports = {}, {}, {}
    cached = {}
    if fast and (root/INDEX).exists():
        with (root/INDEX).open() as f:
            cached = {row['path']: row for row in csv.DictReader(f, delimiter='\t')}
    for p in sorted(available):
        path = Path(p)
        kind = path.suffix[1:] or path.name
        source = kind in EXT or kind in ('Dockerfile','Makefile')
        if not source and p not in members and kind not in ('md','json','jsonl','log','txt','rpt'):
            continue
        if p == LOCAL:
            continue
        symbols, doc, digest = '', '-', '-'
        if source:
            data = (root/p).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            text = texts[p] = data.decode(errors='replace')
            if cached.get(p, {}).get('sha256') == digest:
                old = cached[p]
                kind, symbols, doc = old['type'], old['selected_symbols'], old['module_summary']
            else:
                kind, symbols, doc, imports[p] = source_info(p, text, kind)
        ids = members.get(p, [])
        def values(field):
            return ' | '.join(dict.fromkeys(groups[k][field] for k in ids))
        scope = 'ignored-local' if p in local else 'workspace' if p in tracked else 'workspace-local'
        fields = [scope, p, kind, symbols, doc,
                  ' '.join(ids), values('aliases'), values('backend'), values('status'), digest, values('feedback_loop')]
        rows[p] = dict(zip(FIELDS, fields))
    return rows, groups, texts, imports


def snapshot(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows.values())
    return out.getvalue()


def check(rows, root=ROOT):
    with (root/INDEX).open() as f:
        reader = csv.DictReader(f, delimiter='\t')
        if reader.fieldnames != FIELDS:
            return ['index schema changed']
        stored = {}
        for r in reader:
            if r['path'] in stored or None in r or None in r.values():
                return [f"invalid or duplicate index row: {r['path']}"]
            stored[r['path']] = r
    errors = [f'deleted: {p}' for p,r in stored.items() if p not in rows and r['scope']=='workspace']
    for p, row in rows.items():
        if row['scope'] == 'ignored-local':
            continue
        if p not in stored:
            errors.append(f'new: {p}')
        # Hashes invalidate the parser cache. Only changed search metadata needs a new snapshot.
        elif any(row[k] != stored[p][k] for k in FIELDS if k not in ('scope', 'sha256')):
            errors.append(f'changed: {p}')
        if row['module_summary'].startswith('parse error'):
            errors.append(f'{p}: {row["module_summary"]}')
    return errors


def edges(rows, texts, imports):
    """Literal static references only. A test importing a module is not a passing test."""
    modules = {p[:-3].replace('/', '.').removesuffix('.__init__'): p
               for p in texts if p.endswith('.py')}
    modules['eml_core_rs'] = 'eml-core-rs/eml_core_rs.py'
    rtl = defaultdict(list)
    ffi = {}
    for p, r in rows.items():
        if r['type'] in ('v','sv'):
            for symbol in r['selected_symbols'].split():
                rtl[symbol].append(p)
        if r['type'] == 'rs':
            for name in re.findall(r'extern "C" fn (\w+)', texts[p]):
                ffi[name] = p
    seen = set()
    for p, text in texts.items():
        if p.endswith('.py'):
            for m in re.finditer(r'_bind(?:_optional)?\("([^"]+)"', text):
                if m[1] in ffi:
                    seen.add((p, text.count('\n', 0, m.start())+1, f'binds {m[1]}', ffi[m[1]]))
        for name, line in imports[p]:
            dst = modules.get(name) or modules.get('.'.join((*Path(p).parts[:-1], name)))
            if dst in rows and dst != p:
                seen.add((p, line, 'imports', dst))
        if p.endswith('.lean'):
            for m in re.finditer(r'^import\s+(EML[.\w]*)', text, re.M):
                dst = 'lean/' + m[1].replace('.', '/') + '.lean'
                if dst in rows:
                    seen.add((p, text.count('\n', 0, m.start())+1, 'imports', dst))
        if p.endswith(('.v','.sv')):
            for line, s in enumerate(text.splitlines(), 1):
                m = re.match(r'\s*(\w+)\s*(?:#\s*\(|\s+\w+\s*\()', s)
                if m and len(rtl.get(m[1], [])) == 1 and rtl[m[1]][0] != p:
                    seen.add((p, line, 'possible instance', rtl[m[1]][0]))
    return sorted(seen)


def call_sites(texts):
    """Find possible Python callers by final function name, including from-import aliases."""
    names = set(('schedule_dag_wavefronts compile_algebraic_program compile_and_mine_suite '
                 'gpu_eval_dag_batch eval_dagn_batch eval_dagn_real_f32 rollout_dagn '
                 'wavefront_stats evaluate_ball eval_compiled compile_ode_flow compile_hamiltonian compile_lagrangian').split())
    sites = []
    for p, text in texts.items():
        if not p.endswith('.py') or not any(name in text for name in names):
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        aliases = {a.asname: a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)
                   for a in n.names if a.asname and a.name in names}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            if isinstance(fn, ast.Name):
                name = aliases.get(fn.id, fn.id)
            elif isinstance(fn, ast.Attribute):
                name = fn.attr
            else:
                continue
            if name in names:
                backend = next((ast.unparse(k.value) for k in node.keywords if k.arg == 'backend'), '-')
                sites.append((name, p, node.lineno, backend))
    return sorted(sites)


def references(term, texts):
    # Include aliases and comments as leads. Exact identifier boundaries avoid prefix collisions.
    pat = re.compile(r'(?<!\w)' + re.escape(term) + r'(?!\w)', re.I)
    return [(p, n, s.strip()[:180]) for p, t in texts.items() if pat.search(t)
            for n, s in enumerate(t.splitlines(), 1) if pat.search(s)]


def search(query, rows):
    terms = query.casefold().replace('simultanity', 'simultaneity').split()
    ranked = []
    for p, r in rows.items():
        cols = [p, r['selected_symbols'], r['routes'], r['aliases'], r['backend'], r['status'], r['module_summary'], r['feedback_loop']]
        fields = [c.casefold() for c in cols]
        if all(any(t in c for c in fields) for t in terms):
            score = sum(next(i for i,c in enumerate(fields) if t in c) for t in terms)
            ranked.append((score, p))
    return [p for _, p in sorted(ranked)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('query', nargs='*', help='terms matched together, e.g. wavefront FPGA')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='refresh docs/TOOL_INDEX.tsv')
    mode.add_argument('--check', action='store_true', help='detect missing routes or stale live rows')
    mode.add_argument('--refs', metavar='SYMBOL', help='literal source references with line numbers')
    mode.add_argument('--trace', metavar='PATH', help='show imports, reverse dependencies and related routes')
    mode.add_argument('--feedback', action='store_true',
                      help='follow outputs to consumers, optionally filtered by route, status or terms')
    mode.add_argument('--coverage', action='store_true', help='list reviewed routes and unclassified source counts')
    mode.add_argument('--calls', action='store_true', help='Python compiler and DAG call sites with backend keywords')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    rows, groups, texts, imports = collect(
        fast=not (args.trace or args.check or args.write), strict=args.check or args.write
    )
    if args.write:
        target = ROOT/INDEX
        with tempfile.NamedTemporaryFile('w', dir=target.parent, delete=False) as tmp:
            tmp.write(snapshot(rows))
        Path(tmp.name).chmod(0o644)
        Path(tmp.name).replace(target)
        print(f'Wrote {len(rows)} entries including {len(texts)} source files')
        return
    if args.check:
        errors = check(rows)
        if errors:
            raise SystemExit('\n'.join(errors) + '\nRefresh with python3 scripts/tool_index.py --write')
        print(f'Checked {len(rows)} live rows and {len(groups)} routes')
        return
    if args.calls:
        sites = call_sites(texts)
        print(json.dumps(sites) if args.json else '\n'.join(
            f'{name}\t{p}:{n}\tbackend={backend}' for name,p,n,backend in sites))
        return
    if args.refs:
        refs = references(args.refs, texts)
        print(json.dumps(refs) if args.json else '\n'.join(f'{p}:{n}: {s}' for p,n,s in refs))
        return
    result = {}
    if args.feedback:
        terms = [word.casefold() for arg in args.query for word in arg.split()]
        selected = [r for r in groups.values() if all(
            (term == r['feedback_loop'] if term in FEEDBACK else term in ' '.join(r.values()).casefold())
            for term in terms)]
        selected.sort(key=lambda r: (FEEDBACK.index(r['feedback_loop']), r['route']))
        counts = {k: sum(r['feedback_loop'] == k for r in selected) for k in FEEDBACK}
        if args.json:
            print(json.dumps(dict(counts=counts, routes=selected), ensure_ascii=False, indent=2))
        else:
            print('  '.join(f'{k}={v}' for k,v in counts.items()))
            for r in selected:
                print(f"\n[{r['route']} / {r['feedback_loop']}] {r['output']}")
                print('  Current use:', r['consumer'])
                print('  Possible reuse:', r['opportunity'])
                print('  Inspect:', r['implementation'], r['evidence'])
        return
    if args.trace:
        p = Path(args.trace).as_posix()
        if p not in rows:
            ap.error('supply a live repository-relative indexed path')
        paths = [p]
        result['edges'] = [e for e in edges(rows, texts, imports) if p in (e[0],e[3])]
        stem = Path(p).stem.removeprefix('test_').removesuffix('_summary')
        result['related_by_name'] = sorted(
            other for other in rows if other != p and Path(other).stem in {
                f'test_{stem}', f'{stem}_summary', f'{stem}_output', stem
            } and stem not in ('__init__', 'README', 'run', 'build', 'test', 'bench')
        )
    elif args.coverage:
        paths = []
        counts = defaultdict(lambda: [0,0])
        for p in texts:
            bucket = p.split('/')[0] if '/' in p else '(root)'
            counts[bucket][0] += bool(rows[p]['routes'])
            counts[bucket][1] += 1
        result['reviewed_sources_over_total'] = dict(counts)
        result['parse_errors'] = [p for p,r in rows.items() if r['module_summary'].startswith('parse error')]
    elif args.query:
        paths = search(' '.join(args.query), rows)
    else:
        ap.error('enter search terms or use --coverage, --trace, --refs, --check or --write')
    keys = set(groups) if args.coverage else {k for p in paths for k in rows[p]['routes'].split()}
    result['routes'] = [groups[k] for k in sorted(keys)]
    result['matches'] = [rows[p] for p in paths]
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for r in result['routes']:
        print(f"\n[{r['route']}] {r['backend']} / {r['status']}\n  {r['boundary']}")
        print(f"  Feedback [{r['feedback_loop']}] {r['consumer']}")
        for field in ('implementation','checks','evidence'):
            print(' ', field, r[field].replace('|', '  '))
    for a,n,kind,b in result.get('edges', []):
        print(f'{a}:{n} {kind} {b}')
    for related in result.get('related_by_name', []):
        print('Similar filename (verify manually)', related)
    for p in paths:
        print(p, rows[p]['scope'], rows[p]['module_summary'])
    if args.coverage:
        print('\nSources in reviewed routes / indexed sources')
        for bucket,(n,total) in sorted(counts.items()):
            print(bucket, f'{n}/{total}')
        print('Python parse errors:', result['parse_errors'])
    elif not paths:
        print('No metadata match. Try --refs SYMBOL or search the source directly.')


if __name__ == '__main__':
    main()
