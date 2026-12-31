#!/usr/bin/env python3
"""Token-efficient 3-tier offline reference CLI for layout-systems.

Serves compact index listings (Tier 0), structured cards/tokens (Tier 1),
atomic Markdown docs (Tier 2), cross-system comparisons, and validation.
"""
import argparse
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
skills = root / 'skills'
index = root / 'data/index.json'
comparison = index.with_name('comparisons.json')
systems = 'apple-hig material-3 fluent-2 carbon ant-design'.split()
cross = 'cross-system'
folders = [(s, skills / (s + '-layout')) for s in systems]
guides = folders + [(cross, skills / ('layout-' + k)) for k in ('systems', 'eval')]
categories = sorted('hierarchy spacing grid breakpoints adaptability pattern alignment platform scaffold scales'.split())
header = 'schema_version system spec_version retrieved_at'.split()


def read(path):
    return path.read_text(encoding='utf8')


def load(path):
    return json.loads(read(path))


def pretty(value):
    return json.dumps(value, indent=2)


def estimate(s):
    return (max(len(s), 1) + 3) // 4


def markdown(path):
    raw = read(path)
    head, sep, body = raw[4:].partition('\n---\n')
    meta = {}
    if not sep or not raw.startswith('---\n'):
        return meta, raw, raw

    def scalar(s):
        return s.strip().strip('"').strip("'")

    pending = None
    for row in map(str.strip, head.splitlines()):
        if row.startswith('#'):
            continue
        if pending is not None and row.startswith('- '):
            pending.append(scalar(row[2:]))
        elif ':' in row:
            key, value = map(str.strip, row.split(':', 1))
            pending = None
            if not value:
                pending = meta[key] = []
            elif value.startswith('[') and value.endswith(']'):
                meta[key] = [scalar(x) for x in value[1:-1].split(',') if x.strip()]
            else:
                meta[key] = scalar(value)
    return meta, body, raw


def documents():
    rows = []
    for system, folder in guides:
        for path in sorted((folder / 'references').glob('*.md')):
            m, body, _ = markdown(path)
            ids = m.get('ids')
            if not isinstance(ids, list):
                ids = [m['id']] if m.get('id') else []
            record = dict(path=path.relative_to(root).as_posix(), system=m.get('system', system),
                          skill=folder.name, topic=m.get('topic', path.stem), est_tokens=estimate(body.strip()),
                          spec_version=m.get('spec_version', ''), retrieved_at=m.get('retrieved_at', ''),
                          entry_ids=list(map(str, ids)))
            rows.append((record, m))
    return sorted(rows, key=lambda pair: tuple(pair[0][k] for k in ('system','topic','path')))


def catalog():
    cards, tokens = {}, {}
    for s, folder in folders:
        data = folder / 'data'
        refs = load(data / 'references.json')
        tokens[s] = load(data / 'tokens.json')
        for e in refs.get('entries', []):
            cards[e['id']] = (e, folder)
    return cards, tokens


def render(e, folder, mode='compact'):
    if mode == 'json':
        return pretty({k:v for k,v in e.items() if not k.startswith('_')})
    if mode in ('code', 'full'):
        sample = e['sample']
        block = '```{language}\n{code}\n```'.format_map(sample)
        if mode == 'code':
            return f"# {e['id']} — {sample['title']}\n{block}"
    lines = ['## {id} — {title}'.format_map(e),
             'Component: {component} | Category: {category} | Detail: skills/{}/{detail_doc}'.format(folder.name, **e),
             'Summary: ' + e['summary']]
    def bullets(title, key):
        lines.append(title + ':')
        lines.extend(f'- {item}' for item in e[key])
    bullets('Rules', 'rules')
    if e['tokens_used']:
        lines.append('Tokens: ' + ', '.join(e['tokens_used']))
    bullets('Do', 'do')
    bullets("Don't", 'dont')
    if mode == 'full':
        bullets('When to use', 'when_to_use')
        lines.extend([f"Sample ({sample['title']}):", block, "Source: " + e['source_url']])
    return '\n'.join(lines)


def build():
    cards, tokens = catalog()
    docs = [d for d,m in documents()]
    entries = []
    for key in sorted(cards):
        e, folder = cards[key]
        entries.append(dict(id=key, system=e['system'], skill=folder.name, component=e['component'],
                            category=e['category'], title=e['title'], tags=e['tags'],
                            est_tokens=estimate(render(e, folder)), detail_doc=e['detail_doc']))
    summary = {}
    for s, folder in folders:
        summary[s] = dict(skill=folder.name, entry_count=sum(r['system']==s for r in entries),
                          doc_count=sum(r['system']==s for r in docs),
                          token_sections=[k for k in tokens[s] if k not in header])
    return dict(schema_version='layout-index/v1', systems=summary, total_entries=len(entries),
                total_docs=len(docs), entries=entries, docs=docs)


def locate(name, cards):
    if name in cards:
        e, folder = cards[name]
        return folder / e['detail_doc']
    system, slash, slug = name.partition('/')
    if slash and system != 'skills':
        for d,_ in documents():
            path = root / d['path']
            if system == d['system'] and slug.removesuffix('.md') in (d['topic'], path.stem):
                return path
    path = (root / name).resolve()
    if path.is_relative_to(root) and path.suffix == '.md':
        return path


def show_doc(a, cards):
    path = locate(a.target, cards)
    if not path or not path.is_file():
        raise SystemExit(f"Unknown doc target: {a.target}\nUse an entry ID, <system>/<topic>, or relative path (`layout_ref.py docs`).")
    _, body, raw = markdown(path)
    if not a.section:
        return raw.rstrip() if a.raw else body.strip()
    section = []
    level = 0
    for line in body.splitlines():
        match = re.match(r'^(#{2,6})\s+(.+?)\s*$', line)
        if match:
            depth = len(match[1])
            if depth <= level:
                break
            if not level and a.section.strip().lower() in match[2].strip().lower():
                level = depth
        if level:
            section.append(line)
    if not section:
        raise SystemExit(f"Section '{a.section}' not found in {path.relative_to(root).as_posix()}")
    return '\n'.join(section).strip()


def search(a, cards):
    words = [w.lower() for w in a.query.split()]
    hits = []
    for key,(e,_) in cards.items():
        if a.system and e['system'] != a.system:
            continue
        ident, tags, comp, title, summary, rules = map(str.lower, (
            key, ' '.join(e['tags']), e['component'], e['title'], e['summary'], ' '.join(e['rules'])))
        weight = sum(6*(w in ident) + 5*(w in tags) + 4*(w in comp or w in title)
                     + 2*(w in summary) + (w in rules) for w in words)
        if weight:
            hits.append((-weight,key))
    return [{k:cards[key][0][k] for k in ('id','category','title','summary')}
            for _,key in sorted(hits)[:a.limit]]


def listing(a):
    if a.command == 'search':
        rows = search(a, catalog()[0])
        title = ''
        pattern = '- `{id}` ({category}): {title} — {summary}'
        empty = f"No matches for '{a.query}'."
    else:
        data = load(index) if index.exists() else build()
        if a.command == 'docs':
            rows = data.get('docs', [])
            title = '| Target (`system/topic`) | Est. Tokens | Retrieved | Path |\n|---|---:|---|---|\n'
            pattern = '| `{system}/{topic}` | ~{est_tokens} | {retrieved_at} | `{path}` |'
            empty = 'No matching offline docs.'
        else:
            rows = data['entries']
            title = '| ID | Category | Est. Tokens | Title |\n|---|---|---:|---|\n'
            pattern = '| `{id}` | {category} | ~{est_tokens} | {title} |'
            empty = 'No matching entries.'
        for key in ('system','category'):
            if getattr(a,key,None):
                rows = [r for r in rows if r[key] == getattr(a,key)]
    if a.json:
        return pretty(rows)
    return title + '\n'.join(pattern.format_map(r) for r in rows) if rows else empty

def validate():
    problems = []
    seen, linked = set(), set()

    def check(ok, message):
        if not ok:
            problems.append(message)

    def date(obj):
        return re.match(r'^\d{4}-\d{2}-\d{2}$', str(obj.get('retrieved_at','')))

    check(not (root / 'plugin.json').exists(), 'Root plugin.json must not exist alongside tri-dot manifests.')
    manifests = []
    for app in ('antigravity','claude','codex'):
        p = root / f'.{app}-plugin/plugin.json'
        if not p.is_file():
            problems.append(f'Missing manifest: {p}')
            continue
        obj = load(p)
        manifests.append(obj)
        if app == 'codex':
            check(obj.get('skills') == './skills/', f"{p}: expected skills './skills/'")
        if app == 'antigravity':
            extra = sorted(obj.keys() - 'name displayName version description logo suggestedPrompts author homepage repository disabled'.split())
            check(not extra, f'{p}: unexpected Antigravity top-level fields {extra}')
            logo = obj.get('logo')
            check(not logo or (root / logo).is_file(), f"{p}: missing logo asset '{logo}'")
    for k in ('name','version'):
        values = sorted({str(obj.get(k,'')) for obj in manifests})
        check(len(values)==1 and values[0], f'Manifest {k} mismatch across tri-dot manifests: {values}')
    cli = root / 'scripts/layout_eval.py'
    check(cli.is_file(), f'Missing evaluator CLI: {cli}')
    for _,folder in guides:
        p = folder / 'agents/openai.yaml'
        if p.is_file():
            check('$'+folder.name in read(p), f"{p}: default_prompt must reference '${folder.name}'")
        else:
            problems.append(f'Missing Codex UI metadata: {p}')

    fields = set('id system component category title summary when_to_use rules tokens_used do dont sample tags detail_doc source_url'.split())
    for s, folder in folders:
        t = folder / 'data/tokens.json'
        p = t.with_name('references.json')
        for file in (folder / 'SKILL.md', t, p):
            check(file.is_file(), f'Missing {file}')
        if not (p.is_file() and t.is_file()):
            continue
        refs, tok = load(p), load(t)
        check(set(refs)==set(header+['skill','source_urls','entries']), f'{p}: keys mismatch (got {sorted(refs)})')
        check(refs.get('schema_version')=='layout-reference/v1', f'{p}: invalid schema_version')
        check((refs.get('system'),refs.get('skill')) == (s,folder.name), f'{p}: system/skill mismatch')
        check(date(refs), f'{p}: invalid retrieved_at')
        check((tok.get('schema_version'),tok.get('system')) == ('layout-tokens/v1',s), f'{t}: invalid token header')
        check(date(tok), f'{t}: invalid retrieved_at')
        cards = refs.get('entries',[])
        check(len(cards)>=4, f'{p}: expected >=4 entries, got {len(cards)}')
        for e in cards:
            key = e.get('id')
            if fields != e.keys():
                problems.append(f'{p}: entry {key} key mismatch (missing={sorted(fields-e.keys())}, extra={sorted(e.keys()-fields)})')
                continue
            check(re.match(s+r':[a-z0-9-]+$', key), f"{p}: invalid entry id '{key}'")
            check(key not in seen, f"Duplicate entry id '{key}'")
            seen.add(key)
            check(e['category'] in categories, f"{key}: invalid category '{e['category']}'")
            for field,lo,hi in [('title',3,90),('summary',15,240),('when_to_use',1,5),('rules',2,8),('do/dont',1,4),('tags',2,10)]:
                if field in ('title','summary'):
                    n = len(e[field])
                    check(lo<=n<=hi, f'{key}: {field} length out of bounds ({n})')
                else:
                    check(all(lo<=len(e[f])<=hi for f in field.split('/')), f'{key}: {field} count out of bounds')
            sample = e['sample']
            if set(sample) != {'code','title','language'}:
                problems.append(f'{key}: sample keys mismatch')
            else:
                check(sample['language'] in 'swift kotlin tsx css scss json html'.split() and len(sample['code'].strip())>=20,
                      f'{key}: invalid sample language or too-short code')
            file = folder / e['detail_doc']
            if file.is_file():
                linked.add(file.relative_to(root).as_posix())
            else:
                problems.append(f'{key}: missing detail_doc {file}')
            n = estimate(render(e,folder))
            check(n<=420, f'{key}: compact output ~{n} tokens exceeds 420')
        if s == 'carbon':
            for b in tok.get('breakpoints',[]):
                margin, cols, width = (b[k] for k in ('margin_px','columns','col_px'))
                n = margin*2 + cols*width
                check(n==b['px'], f"carbon breakpoint '{b['name']}': 2*{margin} + {cols}*{width} = {n}, expected {b['px']}")
        if s == 'ant-design':
            for c in tok.get('common_scales',{}).get('verified_1440_compositions',[]):
                n = sum(c['segments_px'])
                check(n==1440, f"ant-design composition '{c['name']}' sums to {n}, expected 1440")

    docs = documents()
    for d,m in docs:
        p,s,topic,n = (d[k] for k in ('path','system','topic','est_tokens'))
        missing = sorted(set('system topic spec_version source_url retrieved_at status'.split())-m.keys())
        check(not missing, f'{p}: missing YAML frontmatter keys {missing}')
        check(s in systems+[cross], f"{p}: invalid frontmatter system '{s}'")
        check(re.match('[a-z0-9-]+$',str(topic)), f"{p}: invalid topic slug '{topic}'")
        check(date(d), f"{p}: invalid retrieved_at '{d['retrieved_at']}'")
        status = m.get('status','')
        check(status in ('active','provisional','superseded'), f"{p}: invalid status '{status}'")
        check(n<=1400, f'{p}: ~{n} tokens exceeds ceiling 1400')
        if s != cross:
            check(p in linked, f'{p}: orphaned doc not referenced by any references.json entry')
            check(d['entry_ids'], f'{p}: missing frontmatter id/ids')
            for key in d['entry_ids']:
                check(key in seen, f"{p}: frontmatter references unknown entry '{key}'")
    if comparison.is_file():
        topics = load(comparison).get('topics',{})
        check(topics, f'{comparison}: no topics defined')
        for topic, rows in topics.items():
            names = {r.get('system') for r in rows}
            if names != set(systems):
                problems.append(f"{comparison}: topic '{topic}' systems mismatch {sorted(names)}")
    else:
        problems.append(f'Missing {comparison}')
    expected = build()
    if index.is_file():
        check(load(index)==expected, f'{index} is stale; run `python3 scripts/layout_ref.py build-index`')
    else:
        problems.append(f'Missing {index} (run build-index)')
    if problems:
        raise SystemExit('\n'.join('ERROR: '+msg for msg in problems))
    return f'OK: validated {len(systems)} systems, {len(seen)} reference entries, {len(docs)} offline docs, tri-dot manifests, math invariants, and synced index.json.'


def run(a):
    cmd = a.command
    if cmd == 'validate':
        return validate()
    if cmd == 'build-index':
        data = build()
        index.parent.mkdir(exist_ok=True,parents=True)
        index.write_text(pretty(data)+'\n', encoding='utf8')
        return f"Wrote {index} ({data['total_entries']} entries, {data['total_docs']} offline docs across {len(systems)} systems + cross-system)"
    if cmd in ('index','docs','search'):
        return listing(a)
    if cmd == 'compare':
        topics = load(comparison).get('topics',{})
        if a.topic not in topics:
            raise SystemExit(f"Unknown topic '{a.topic}'. Choose from: {', '.join(topics)}")
        return '\n'.join([f'### Cross-System Comparison: {a.topic}\n', '| System | Guidance |','|---|---|'] +
                         ['| `{system}` | {guidance} |'.format_map(r) for r in topics[a.topic]])
    cards, tokens = catalog()
    if cmd == 'doc':
        return show_doc(a,cards)
    if cmd == 'get':
        if a.entry_id not in cards:
            raise SystemExit(f'Unknown entry ID: {a.entry_id}\nRun `layout_ref.py index` to list valid IDs.')
        return render(*cards[a.entry_id], a.format)
    data = tokens[a.system]
    if a.section and a.section not in data:
        available = ', '.join(k for k in data if k not in header[:2])
        raise SystemExit(f"Unknown section '{a.section}' for {a.system}. Available: {available}")
    return pretty({a.section:data[a.section]} if a.section else data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Token-efficient offline reference CLI for layout-systems.')
    add = parser.add_subparsers(required=True,dest='command').add_parser
    add('build-index',help='Generate data/index.json from per-skill references and docs.')
    idx = add('index',help='List compact Tier-1 entry index (Tier 0).')
    docs = add('docs',help='List all atomic offline Markdown reference docs (Tier 2).')
    doc = add('doc',help='Read one offline Markdown reference doc (or single heading section).').add_argument
    doc('target',help='Entry ID, <system>/<topic>, or relative .md path')
    doc('--section',help='Optional heading substring to extract')
    doc('--raw',action='store_true',help='Include YAML frontmatter')
    get = add('get',help='Fetch a single structured reference entry (Tier 1).').add_argument
    get('entry_id',help='Entry ID, e.g. material-3:canonical-list-detail')
    get('--format',default='compact',choices='compact code full json'.split())
    tok = add('tokens',help='Fetch exact structured tokens for one system.').add_argument
    tok('system',choices=sorted(systems))
    tok('--section',help='Optional top-level key inside tokens.json')
    query = add('search',help='Keyword/tag search across all systems.')
    query.add_argument('query',help='Search keywords')
    for sub in (idx,docs,query):
        sub.add_argument('--system',choices=sorted(systems+([cross] if sub is docs else [])))
        if sub is idx:
            sub.add_argument('--category',choices=categories)
        if sub is query:
            sub.add_argument('--limit',default=5,type=int)
        sub.add_argument('--json',action='store_true')
    add('compare',help='Compare all 5 systems on one layout dimension.').add_argument(
        'topic',help='Comparison topic (e.g. spacing, breakpoints, grid, touch-targets, adaptation, rtl)')
    add('validate',help='Validate manifests, schemas, frontmatter, orphans, math invariants, and index sync.')
    print(run(parser.parse_args()))
