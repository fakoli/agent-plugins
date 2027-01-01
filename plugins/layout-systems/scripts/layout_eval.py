#!/usr/bin/env python3
"""Deterministic, offline layout evaluator CLI for layout-systems.

Scores CSS, SCSS, HTML, TSX, JSX, Swift, and Kotlin files against the
5-dimension, 100-point Layout Systems Eval Rubric v1 using live tokens.
"""
import argparse
import json
import re
from bisect import bisect_left
from operator import itemgetter
from pathlib import Path

systems = 'ant-design apple-hig carbon fluent-2 material-3'.split()
web = '.css .scss .html .tsx .jsx'.split()
dimensions = dict(token_fidelity='Token Fidelity', grid_and_structure='Grid & Structure',
                  adaptability_and_responsiveness='Adaptability & Responsiveness',
                  accessibility_and_ergonomics='Accessibility & Ergonomics',
                  i18n_and_platform_craft='i18n & Platform Craft')
TOKEN, GRID, ADAPT, ACCESS, CRAFT = dimensions
cost = dict(P0=10,P1=5,P2=2,P3=1)
bands = [dict(min=lo,max=hi,label=name) for lo,hi,name in (
    (90,100,'Exemplary'), (75,89,'Solid'), (60,74,'Needs Revision'), (0,59,'Off-Spec'))]


def pixels(s):
    return map(int,re.findall(r'(?<![a-z0-9_.-])(\d+)\s*px\b',s,re.I))


def inspect_file(path, system, t, findings):
    text = path.read_text(encoding='utf8',errors='replace')
    absolute = path.resolve()
    cwd = Path.cwd().resolve()
    name = (absolute.relative_to(cwd) if absolute.is_relative_to(cwd) else path).as_posix()
    breaks = [m.start() for m in re.finditer('\n',text)]

    def search(pattern):
        return re.search(pattern,text,re.I)

    def matches(pattern, flags=0):
        return re.finditer(pattern,text,flags)

    def emit(at, severity, dimension, rule, doc, message):
        line = at if isinstance(at,int) else bisect_left(breaks,at.start())+1
        universal = '/' in doc
        findings.append(dict(rule_id=('univ' if universal else system)+':'+rule,
                             severity='P'+str(severity), dimension=dimension,file=name,line=line,
                             message=message,remediation_doc=doc if universal else system+'/'+doc))

    rubric = 'cross-system/evaluation-rubric'
    for m in matches(r'(?<![a-z-])width\s*:\s*(\d+)\s*px\b',re.I):
        n = int(m[1])
        if n >= 1000:
            pos = m.start()
            left, right = text.rfind('{',0,pos), text.find('}',pos)
            if min(left,right)<0:
                left = text.rfind('\n',0,pos)+1
                right = text.find('\n',pos)
            block = text[left:right+1 if right>=0 else None]
            if not re.search(r'\bmax-width\s*:|min\(',block,re.I):
                emit(m,1,ADAPT,'fixed-width-overflow',rubric,
                     f'Fixed width `{n}px` without `max-width` or `min()` risks horizontal overflow on narrow viewports.')
    if path.suffix.lower() in web and not search(r'@media|@container|useBreakpoint|sizeClass|\b(?:xs|sm|md|lg|x{1,3}l)\s*='):
        multi_grid = next((
            m for m in matches(r'grid-template-columns\s*:\s*([^;{}]+)', re.I)
            if not re.fullmatch(r'(?:none|1fr|minmax\([^,]+,\s*1fr\))', m[1].strip(), re.I)
            and re.search(r'\s', m[1].strip())
        ), None)
        col_m = multi_grid or (search(r'<Col\b') if len(re.findall(r'<Col\b', text)) >= 2 else None)
        if col_m:
            emit(col_m, 2, ADAPT, 'missing-responsive-rules', rubric,
                 'Multi-column layout has no responsive breakpoints (`@media`, `@container`, `useBreakpoint`, or size-class/span props).')

    if system == 'apple-hig':
        tv = t['safe_areas']['tvos']
        clear = t['visionos']['button_clear_spacing_min_pt']
        for m in matches(r'UIDevice\.current\.userInterfaceIdiom'):
            emit(m,1,ADAPT,'device-idiom-branching','size-classes',
                 'Avoid branching layout on `UIDevice.current.userInterfaceIdiom`; adapt using `UserInterfaceSizeClass` instead.')
        lines = text.splitlines()
        for i,line in enumerate(lines):
            if '.ignoresSafeArea(' in line and re.search(r'\b(Button|Navigation\w*|TabView)\b','\n'.join(lines[max(0,i-2):i+3])):
                emit(i+1,0,ACCESS,'ignores-safe-area-interactive','guides-and-safe-areas',
                     'Interactive navigation or button chrome uses `.ignoresSafeArea()`; extend only backgrounds, not controls.')
        for m in matches(r'(alignment|textAlignment|edges|padding|frame)\s*[:=(]\s*\.(left|right)\b|\.(left|right)Anchor\b'):
            emit(m,2,CRAFT,'physical-alignment','right-to-left',
                 'Hardcoded `.left`/`.right` breaks automatic RTL mirroring; use `.leading`/`.trailing`.')
        if re.search(r'\btv(OS|os)\b|overscan|safeZone|UICollectionViewFlowLayout',text):
            for axis, sides in [('top/bottom','top|bottom'),('leading/trailing','leading|trailing|left|right')]:
                floor = tv[axis.replace('/','_')+'_inset_pt']
                for m in matches(rf'\b(?:{sides})(?:Inset|Padding|Margin)?\s*[:=]\s*(\d+)\b',re.I):
                    n = int(m[1])
                    if 0<n<floor:
                        emit(m,1,CRAFT,'tvos-safe-zone','tvos-grids-and-safe-zone',
                             f'tvOS {axis} inset `{n}pt` is below the `{floor}pt` overscan safe zone.')
        if re.search(r'\bvision(OS|os)\b|RealityView|defaultWindowPlacement|\.ornament\(',text):
            for m in matches(r'\bspacing\s*[:=]\s*(\d+)\b'):
                n = int(m[1])
                if 0<n<clear:
                    emit(m,1,ACCESS,'visionos-button-spacing','visionos-spatial-layout',
                         f'visionOS control spacing `{n}pt` is below the `{clear}pt` minimum clear gap.')
        return

    material = system == 'material-3'
    fluent = system == 'fluent-2'
    carbon = system == 'carbon'
    ramp = 'global-spacing-ramp'
    raster = '24-column-raster-and-handoff'
    api = 'grid-row-col-api'
    if fluent or material:
        unit = t['unit_system']
        floor = (unit['touch_target_min_dp'] if material else unit['touch_target_min']['ios_web'])['width']
        indicator = r'min[-_]?(height|width)|button|touch|target' + ('|hit' if material else '')
        size = r'(?<![a-z-])(?:min[-_]?)?(height|width|size)\s*[:=(]' if material else r'(?<![a-z-])(?:min[-_]?)?(height|width)\s*[:=]'
        size += r"""\s*['"]?(\d+)\s*""" + (r'(?:px|dp)\b' if material else r'px\b')
        for i,line in enumerate(text.splitlines(),1):
            if re.search('font|line-height|border|radius',line,re.I) or not re.search(indicator,line,re.I):
                continue
            for m in re.finditer(size,line,re.I):
                n = int(m[2])
                if 0<n<floor:
                    message = (f'Interactive target dimension `{n}` is below the Material 3 `{floor}dp/{floor}px` minimum.'
                               if material else f"Control size `{n}px` is below Fluent 2's `{floor}px` minimum web/iOS target.")
                    emit(i,1,ACCESS,'touch-target-floor','density' if material else ramp,message)
                    break

    if material:
        density = search(r"""(data-density|density|visualDensity)\s*[:=]\s*['"]?(-[123]|compact|high)\b""")
        if density and search(r'\b(menu|dropdown|snackbar|dialog)\b'):
            avoid = ', '.join(t['density']['avoid_high_density_components'])
            emit(density,0,ACCESS,'high-density-overlay','density',f'Negative/high density should not be applied to {avoid}.')
        def direction(lang):
            return search(rf"""dir\s*=\s*["']{lang}["']|direction\s*:\s*{lang}""")
        if direction('rtl'):
            rtl = 'bidirectionality-rtl'
            for m in matches(r'\b(margin|padding)(-left|-right|Left|Right)\s*:'):
                emit(m,1,CRAFT,'rtl-physical-spacing',rtl,
                     'RTL layout uses physical left/right spacing; use logical `inline-start`/`inline-end` (`leading`/`trailing`).')
            media = search(r"""<(video|audio|progress)\b|class\s*=\s*["'][^"']*media[-_]player""")
            if media and not direction('ltr'):
                emit(media,1,CRAFT,'rtl-media-unpinned',rtl,
                     'Media player or playback progress in an RTL view must stay pinned to `direction: ltr` / `dir="ltr"`.')
        panes = list(matches(r"""data-pane\s*=|<Pane\b|class\s*=\s*["'][^"']*\bpane-\d+\b"""))
        limit = t['scaffold_panes']['max_visible_panes']
        if len(panes)>limit:
            emit(panes[limit],0,GRID,'exceeds-three-panes','scaffold-panes',
                 f'Detected {len(panes)} panes; Material 3 allows at most {limit} visible panes simultaneously.')
        return

    if fluent:
        allowed = {r['value'] for r in t['spacing_ramp']}
        for m in matches(r'\bsize(440|140|180|600)\b'):
            emit(m,0,TOKEN,'invalid-spacing-token',ramp,
                 f'Token `{m[0]}` does not exist on the Fluent 2 17-token spacing ramp.')
    if carbon:
        allowed = {0, *(r['px'] for r in t['spacing_scale'])}
        for m in matches(r'(\$|--cds-)spacing-(00|14)\b'):
            emit(m,0,TOKEN,'invalid-spacing-token','spacing-scale',
                 f'Token `{m[0]}` does not exist in Carbon; use bare `0` and `$spacing-01`–`$spacing-13`.')

    for m in matches(r'\b(?:padding|margin|(?:row-|column-)?gap)(?:-(?:top|right|bottom|left|(?:inline|block)(?:-start|-end)?))?\s*:\s*([^;{}]+)',re.I):
        for n in pixels(m[1]):
            if fluent and n<=64 and n not in allowed:
                emit(m,2,TOKEN,'off-ramp-spacing',ramp,f'Spacing `{n}px` is off the Fluent 2 4px/icon-exception ramp.')
            elif carbon and n<=160 and n not in allowed:
                emit(m,2,TOKEN,'off-scale-spacing','spacing-scale',f'Spacing `{n}px` is off the Carbon spacing scale.')
            elif system=='ant-design' and n%2:
                emit(m,2,TOKEN,'odd-px-value',raster,f"Odd pixel value `{n}px` violates Ant Design's even-number / 8-fold spacing rule.")

    queries = matches(r'@media[^{]+',re.I)
    if fluent:
        def dead(m,msg):
            emit(m,1,ADAPT,'breakpoint-dead-zone','breakpoints-and-composition',msg)
        starts, ends = [], []
        for m in queries:
            if re.search(r'width\s*[<>]\s*\d+\s*px',m[0]):
                dead(m,'Strict `<` or `>` range media query risks 1px dead zones; use inclusive `min-width`/`max-width`.')
            else:
                for bound,value in re.findall(r'(min|max)-width\s*:\s*(\d+)\s*px',m[0],re.I):
                    if bound.lower()=='min':
                        starts.append(int(value))
                    else:
                        ends.append((int(value),m))
        for high,m in ends:
            for low in starts:
                if high+2<=low<=high+4:
                    dead(m,f'Gap between `max-width: {high}px` and `min-width: {low}px` creates a dead zone.')
    elif carbon:
        wrong = {768,1024,1280}.difference(b['px'] for b in t['breakpoints'])
        columns = 'breakpoints-and-columns'
        for m in queries:
            for n in pixels(m[0]):
                if n in wrong:
                    emit(m,1,ADAPT,'wrong-breakpoints',columns,
                         f'Breakpoint `{n}px` is not a Carbon 2x Grid breakpoint (320, 672, 1056, 1312, 1584px).')
        for m in matches(r'repeat\(\s*12\s*,'):
            emit(m,1,GRID,'twelve-column-grid',columns,'Carbon 2x Grid uses 4/8/16 columns, not a 12-column grid.')
        if not re.search(r'<Stack\b|\bgap\s*:',text):
            for m in matches(r'([>+]\s*\*|:not\(:(first|last)-child\)|\.(item|card)\b)[^{]*\{[^}]*\bmargin-(top|bottom)\s*:',re.I):
                emit(m,2,GRID,'child-margin-instead-of-stack','stack-component',
                     'Child/sibling vertical margin used without parent `Stack` or `gap`.')
    else:
        limit = t['raster']['horizontal_box_count']['max']
        for m in matches(r'\bgutter\s*=\s*\{?\s*(\d+)'):
            n = int(m[1])
            if n%2:
                emit(m,2,TOKEN,'odd-px-value',api,f"Odd gutter value `{n}` violates Ant Design's `(16 + 8n)px` even-number rule.")
        for row in matches(r'<Row\b[^>]*>(.*?)</Row>',re.S):
            depth = count = 0
            for child in re.finditer(r'<(/?)([a-zA-Z][a-zA-Z0-9_.]*)\b([^>]*)>',row[1]):
                closing,tag,attrs = child.groups()
                if closing:
                    depth -= bool(depth)
                else:
                    if not depth:
                        if tag == 'Col':
                            count += 1
                        else:
                            line = bisect_left(breaks,row.start(1)+child.start())+1
                            emit(line,0,GRID,'row-non-col-child',api,
                                 f"Direct child `<{tag}>` inside `<Row>` breaks Ant Design's `Row > Col > content` nesting rule.")
                    if tag.lower() not in ('br','hr','img','input','meta','link') and not attrs.rstrip().endswith('/'):
                        depth += 1
            if count>limit:
                emit(row,2,GRID,'too-many-cols-in-row',raster,
                     f'`<Row>` has {count} direct `<Col>` children; Ant Design recommends 1–{limit} horizontal boxes per row.')
        for m in matches(r"""<Sider\b[^>]*width\s*=\s*(\{?\s*['"]\d+%['"]\s*\}?|\{\{\s*[^}]*%\s*\}\})[^>]*>"""):
            emit(m,1,ADAPT,'percent-width-sider','adaptation-archetypes',
                 '`<Sider>` uses a percentage width; Left-Right shells fix the sidebar width (e.g., 208px, 272px, 64px).')
        grid = search(r'display\s*:\s*grid|grid-template-columns')
        if grid and search(r'\b\d+fr\b|white-space\s*:\s*nowrap|overflow\s*:\s*hidden') and not re.search(r'(min-width|minWidth)\s*:\s*0|minmax\(\s*0\s*,',text):
            emit(grid,2,GRID,'missing-grid-min-width-zero',api,
                 'Grid container with fractional tracks or nowrap/overflow content lacks `min-width: 0` or `minmax(0, ...)`.')


def score(system, paths, comparing):
    files, absent = [], []
    for arg in paths:
        path = Path(arg)
        if not path.exists():
            absent.append(arg)
        elif path.is_file():
            files.append(path)
        else:
            files.extend(sorted(f for f in path.rglob('*') if f.suffix.lower() in web+['.swift','.kt'] and f.is_file()))
    if absent:
        label = 'variant path' if comparing else 'path(s)'
        raise SystemExit(f"ERROR: {label} not found: {', '.join(absent)}")
    t = tokens(system)
    findings = []
    for file in files:
        inspect_file(file,system,t,findings)
    findings.sort(key=itemgetter('severity','file','line','rule_id'))
    points = dict.fromkeys(dimensions,20)
    counts = dict.fromkeys(cost,0)
    for f in findings:
        severity, key = f['severity'], f['dimension']
        counts[severity] += 1
        points[key] = max(points[key]-cost[severity],0)
    total = sum(points.values())
    band = next(b['label'] for b in bands if total>=b['min'])
    return dict(schema_version='layout-eval/v1',system=system,files_scanned=len(files),total_score=total,
                band=band,dimensions=points,severity_counts=counts,findings=findings)


def tokens(system):
    path = Path(__file__).resolve().parents[1] / 'skills' / (system+'-layout') / 'data/tokens.json'
    return json.loads(path.read_text(encoding='utf8'))


def rank(v):
    c = v['severity_counts']
    return -v['total_score'],c['P0'],c['P1'],len(v['findings']),v['variant']


def evaluate(a):
    s = a.system
    if a.command == 'scan':
        return score(s,a.paths,False)
    if a.command == 'rubric':
        data = dict(schema_version='layout-eval-rubric/v1',system=s or 'cross-system',max_total=100,
                    dimensions=[dict(key=k,label=l,max_points=20) for k,l in dimensions.items()],
                    severity_penalties=cost,bands=bands)
        if s:
            data['spec_version'] = tokens(s).get('spec_version','')
        return data
    if len(a.paths)<2:
        raise SystemExit('ERROR: compare-variants requires at least 2 variant paths.')
    results = sorted((dict(variant=p,**score(s,[p],True)) for p in a.paths),key=rank)
    best = results[0]
    return dict(schema_version='layout-eval-compare/v1',system=s,winner=best['variant'],
                winner_eligible=not best['severity_counts']['P0'],rankings=results)


def display(a,data):
    if a.json:
        print(json.dumps(data,indent=2))
    elif a.command == 'rubric':
        print('## Layout Systems Eval Rubric v1'+(f' ({a.system})' if a.system else ''))
        print('| Dimension | Key | Max Pts |\n|---|---|---:|')
        for key,label in dimensions.items():
            print(f'| {label} | `{key}` | 20 |')
        print('\nPenalties: '+', '.join(f'{k}=-{v}' for k,v in cost.items()))
        print('Bands: 90-100 Exemplary | 75-89 Solid | 60-74 Needs Revision | <60 Off-Spec')
    elif a.command == 'scan':
        print('## Layout Eval — `{system}` ({total_score}/100, {band})'.format_map(data))
        print('Files scanned: {files_scanned} | Findings: '.format_map(data)+
              ', '.join(f'{k}={v}' for k,v in data['severity_counts'].items()))
        print('\n| Dimension | Score |\n|---|---:|')
        for k,v in data['dimensions'].items():
            print(f'| {dimensions[k]} | {v}/20 |')
        print('\n### Findings' if data['findings'] else '\nNo deterministic layout violations found.')
        for f in data['findings']:
            print('- **[{severity}]** `{rule_id}` at `{file}:{line}` — {message} (ref: `{remediation_doc}`)'.format_map(f))
    else:
        print('## Variant Comparison — `{system}`\nTop-ranked: `{winner}` (eligible={winner_eligible})\n'.format_map(data))
        print('| Rank | Variant | Score | Band | P0 | P1 | P2 | P3 |\n|---:|---|---:|---|---:|---:|---:|---:|')
        for i,r in enumerate(data['rankings'],1):
            print('| {} | `{variant}` | {total_score}/100 | {band} | {} |'.format(
                i,' | '.join(map(str,r['severity_counts'].values())),**r))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Deterministic offline layout evaluator for layout-systems.')
    add = parser.add_subparsers(required=True,dest='command').add_parser
    for command,help_text,paths in [
        ('scan','Scan files or directories against one design system.','Files or directories to evaluate'),
        ('compare-variants','Rank two or more candidate layouts against one system.','Candidate files or directories'),
        ('rubric','Print the 5-dimension, 100-point rubric.',None)]:
        option = add(command,help=help_text).add_argument
        option('--system',choices=systems,required=bool(paths))
        if paths:
            option('paths',nargs='+',help=paths)
        option('--json',action='store_true')
    args = parser.parse_args()
    display(args,evaluate(args))
