"""Daily planner for the Unfiltered Zoo automation: 2 Reels + 2 posts a day.

    python daily.py build                  rebuild automation/queue.json from every idea source
    python daily.py schedule [START]       rebuild automation/schedule.json from START (default: today, India time)
    python daily.py scaffold DATE          create automation/days/DATE with plan.json and editable specs
    python daily.py render DATE            render every spec in that folder to automation/days/DATE/out
    python daily.py check DATE             fail if any spec is unfinished (TODO, missing caption or alt text)
    python daily.py done DATE LINK         record delivery in status.json and automation/log.md
    python daily.py art DATE               draw scene art for slides with a scene note (free GPU quota)
    python daily.py critic DATE            score gate: comedy needs 8.5+, feeling 8.0+, and no blocker (automation/CRITIC.md)
    python daily.py deliver DATE           host media publicly, write the shuffled publish plan, record the day
    python daily.py media-branch DATE      fallback delivery: push the day's media to the daily-media branch
    python daily.py today                  print today's date in India time

Planning is deterministic: the same queue gives the same schedule. Nothing here posts anywhere.
"""
import ast, datetime as dt, hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUTO = ROOT / 'automation'
sys.path.insert(0, str(HERE))

CAST = ['Leo', 'Frankie', 'Rocky', 'Ginger', 'Pablo', 'Coco']
SPECIES = {'Leo': 'a cartoon lion with a brown mane and crossed arms', 'Frankie': 'a cartoon green frog in an olive hoodie',
           'Rocky': 'a cartoon grey raccoon with a dark mask', 'Ginger': 'an orange tabby cartoon cat with a sideways glance',
           'Pablo': 'a cartoon penguin in a red scarf', 'Coco': 'a relaxed cartoon brown bear'}
HASHTAGS = '#TheUnfilteredZoo #RelatableMemes #FunnyMemes #RelatableHumor #AnimalComics'
MAX_HASHTAGS = 5  # Instagram's reported limit per post since Dec 2025, caption and first comment together
TOPIC_TAGS = [  # first match wins; every set is the brand tag plus four people actually search
    ('exam', r'\b(exams?|viva|syllabus|professor|attendance|semester|hostel|marks|roll number|class|college|school|teacher|study)\b',
     '#TheUnfilteredZoo #ExamMemes #StudentLife #CollegeMemes #StudentMemes'),
    ('jobs', r'\b(cv|resume|recruiter|interview|candidates?|job (application|portal)s?)\b',
     '#TheUnfilteredZoo #JobSearch #JobHunt #CorporateMemes #WorkMemes'),
    ('tech', r'\b(git|code|developer|dev|deploy|production|bug|qa|checkout)\b',
     '#TheUnfilteredZoo #ProgrammerHumor #DeveloperLife #CodingMemes #WorkMemes'),
    ('work', r'\b(manager|meeting|hr|client|salary|raise|office|stand-up|team|boss|promoted|leave|unread|self-review|work|monday|shift)\b',
     '#TheUnfilteredZoo #CorporateMemes #OfficeHumor #WorkMemes #CorporateLife'),
]


def hashtags_for(spec, reel=False):
    """A post's own hashtags, or the set that matches its words."""
    if spec.get('hashtags'):
        return spec['hashtags']
    words = json.dumps([spec.get(k) for k in ('title', 'slides', 'beats', 'hook', 'caption')], ensure_ascii=False).lower()
    tags = next((t for _, pattern, t in TOPIC_TAGS if re.search(pattern, words)), HASHTAGS)
    return tags.replace('#AnimalComics', '#CartoonComedy') if reel else tags
REELS_FIRST = ['R-20261213-02', 'Z122', 'R-20261213-04', 'R-20261213-01', 'R-20261213-03']
POSTS_FIRST = ['P-20261213-11', 'Z076', 'P-20261213-02', 'Z134', 'P-20261213-09', 'Z083', 'Z127',
               'P-20261213-10', 'Z021', 'P-20261213-12']
SERIES_GAP = 3  # days between two items of the same series
# Post shapes shuffle by date: a solo image, a 2-slide pair or a 5-slide cluster (creator request, 13 Dec 2026).
SHAPES = [1, 1, 1, 2, 2, 3, 3, 4, 5, 5]  # overridden by automation/plan.json
SLOT_TIMES = ['12:15', '17:15', '21:15']  # India time; must match the publisher's cron
MEDIA_REPO = 'https://github.com/AnshBajpai05/unfiltered-zoo-media.git'
MEDIA_URL = 'https://anshbajpai05.github.io/unfiltered-zoo-media'


def safe_id(ident):
    """Filenames become public URLs: keep them to letters, digits, '-' and '_'."""
    return re.sub(r'[^A-Za-z0-9_-]+', '_', str(ident))


def flat(entries):
    return [i for e in entries for i in (e if isinstance(e, list) else [e])]


def single(x):
    if x['kind'] != 'post' or x.get('series') or x.get('pin'):
        return False
    if x.get('spec'):
        return len(x['spec']['slides']) == 1
    return x.get('fmt') in ('Picture', 'Siblings', 'Me & Twin')


def plan_config():
    return load(AUTO / 'plan.json', {'default': {'reels': 2, 'posts': 2}})


def counts_for(day):
    """How many Reels and posts a day gets, from automation/plan.json."""
    cfg = plan_config()
    for phase in cfg.get('phases', []):
        if phase['from'] <= day <= phase['to']:
            return {'reel': phase['reels'], 'post': phase['posts']}
    d = cfg.get('default', {'reels': 2, 'posts': 2})
    return {'reel': d['reels'], 'post': d['posts']}


def shape_for(day, slot):
    shapes = plan_config().get('shapes', SHAPES)
    return shapes[int(hashlib.md5(f'{day}/{slot}'.encode()).hexdigest(), 16) % len(shapes)]


def today():
    return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date().isoformat()


def load(path, default=None):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf8')


# ---------------------------------------------------------------- queue
def app_arrays():
    src = (HERE / 'app.js').read_text(encoding='utf8')
    out = {}
    for name in ('twinIdeas', 'siblingIdeas'):
        out[name] = json.loads(re.search(r'const ' + name + r'\s*=\s*(\[.*?\n\])', src, re.S).group(1))
    rows = ast.literal_eval(re.search(r'const features\s*=\s*(\[.*?\n\])\.map', src, re.S).group(1))
    out['features'] = [dict(id=('H' if i < 6 else 'R') + str(i % 6 + 1).zfill(3), fmt='Picture', cast=c, mood=m, title=t,
                            parts=[line], aside=a, pose=p) for i, (c, m, t, line, a, p) in enumerate(rows)]
    return out


def bank_library():
    """The 150 bank scenes, parsed by codes/studio.py. Loaded by path because codes/studio/ is now a package."""
    import importlib.util

    spec = importlib.util.spec_from_file_location('zoo_studio_app', HERE / 'studio.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.library()


def build():
    items = []
    for x in bank_library():
        items.append(dict(x, kind='reel' if x['fmt'] == 'Reel' else 'post', source='bank'))
    arrays = app_arrays()
    for x in arrays['siblingIdeas']:
        items.append(dict(x, partner=x.get('twin'), kind='reel' if x['fmt'] == 'Reel' else 'post', source='siblings'))
    for x in arrays['twinIdeas']:
        items.append(dict(x, partner=x.get('twin'), kind='post', source='twins'))
    for x in arrays['features']:
        items.append(dict(x, kind='post', source='visual-series'))
    for x in load(AUTO / 'trend_remixes.json')['items']:
        items.append(dict(x, source='trend-remixes'))
    for f in sorted((AUTO / 'originals').glob('*.json')) if (AUTO / 'originals').exists() else []:
        items.append(dict(load(f), source='daily-originals'))
    adapted = {x['adapted_from'] for x in items if x.get('adapted_from')}  # rewritten as an original: don't run the joke twice
    items = [x for x in items if x['id'] not in adapted]
    ids = [x['id'] for x in items]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise SystemExit(f'Repeated IDs: {sorted(dupes)}')
    save(AUTO / 'queue.json', {'built': today(), 'count': len(items), 'items': items})
    print(len(items), 'ideas:', sum(x['kind'] == 'reel' for x in items), 'reels,', sum(x['kind'] == 'post' for x in items), 'posts')
    return items


# ---------------------------------------------------------------- schedule
def interleave(items, first):
    head = [x for i in first for x in items if x['id'] == i]
    rest = [x for x in items if x['id'] not in first]
    def spread(group):
        # Spread each source (bank, siblings, twins, series...) evenly through the character's run.
        by = {}
        for x in sorted(group, key=lambda x: x['id']):
            by.setdefault((x['source'], x['id'][0]), []).append(x)
        ranked = sorted(((i + .5) / len(v), x['id']) for v in by.values() for i, x in enumerate(v))
        lookup = {x['id']: x for x in group}
        return [lookup[i] for _, i in ranked]
    groups = {c: spread([x for x in rest if x['cast'] == c]) for c in CAST + ['Ensemble']}
    out = list(head)
    while any(groups.values()):
        for c in CAST + ['Ensemble']:
            if groups[c]:
                out.append(groups[c].pop(0))
    return out


def in_window(x, day):
    w = x.get('window')
    return not w or w[0] <= day <= w[1]


def schedule(start=None):
    queue = load(AUTO / 'queue.json') or {'items': build()}
    start = start or today()
    old = load(AUTO / 'schedule.json', {'days': {}})
    # Keep days that already happened so history is stable; replan from start onwards.
    kept = {d: v for d, v in old.get('days', {}).items() if d < start}
    used = {i for v in kept.values() for i in v['reels'] + flat(v['posts'])}
    items = [x for x in queue['items'] if x['id'] not in used]
    pinned = {}
    for x in items:
        if x.get('pin') and x['pin'] >= start:
            pinned.setdefault(x['pin'], []).append(x)
    pins = {x['id'] for v in pinned.values() for x in v}
    pools = {k: interleave([x for x in items if x['kind'] == k and x['id'] not in pins], REELS_FIRST if k == 'reel' else POSTS_FIRST)
             for k in ('reel', 'post')}
    days, last_series = dict(kept), {}
    day = dt.date.fromisoformat(start)
    while len(days) < 400:
        d = day.isoformat()
        want = counts_for(d)
        plan, leads, ensemble = {'reels': [], 'posts': []}, set(), False
        for kind, key in (('reel', 'reels'), ('post', 'posts')):
            for x in pinned.get(d, []):
                if x['kind'] == kind and len(plan[key]) < want[kind]:
                    plan[key].append(x['id'])
                    leads.add(x['cast'])
            pool = pools[kind]
            pool[:] = [x for x in pool if not x.get('window') or x['window'][1] >= d]
            while len(plan[key]) < want[kind]:
                def ok(x, strict):
                    if not in_window(x, d):
                        return False
                    s = x.get('series')
                    if s and s in last_series and (day - last_series[s]).days < SERIES_GAP:
                        return False
                    if strict:
                        return (x['cast'] == 'Ensemble' and not ensemble) or (x['cast'] != 'Ensemble' and x['cast'] not in leads)
                    return True
                pick = next((x for x in pool if ok(x, True)), None) or next((x for x in pool if ok(x, False)), None)
                if not pick:
                    if kind == 'reel':
                        plan[key].append('NEW')
                        continue
                    break
                pool.remove(pick)
                entry = pick['id']
                if kind == 'post' and single(pick):
                    size = shape_for(d, len(plan[key]))
                    bundle, casts = [pick['id']], {pick['cast']}
                    for x in list(pool):
                        if len(bundle) >= size:
                            break
                        if single(x) and in_window(x, d) and x['cast'] not in casts:
                            pool.remove(x)
                            bundle.append(x['id'])
                            casts.add(x['cast'])
                    if len(bundle) > 1:
                        entry = bundle
                plan[key].append(entry)
                leads.add(pick['cast'])
                ensemble |= pick['cast'] == 'Ensemble'
                if pick.get('series'):
                    last_series[pick['series']] = day
        if not plan['posts'] and (not want['reel'] or not pools['reel']) and not any(p > d for p in pinned):
            break
        days[d] = plan
        day += dt.timedelta(days=1)
    save(AUTO / 'schedule.json', {'start': min(days) if days else start, 'days': days})
    new_from = next((d for d, v in sorted(days.items()) if 'NEW' in v['reels']), None)
    reel_days = sum(1 for v in days.values() if v['reels'])
    print(f'{len(days)} days planned to {max(days)}; {reel_days} with Reels. '
          f'Bank Reels run out on {new_from or "n/a"}; after the bank runs dry Claude writes new ideas daily.')


# ---------------------------------------------------------------- scaffold
TOKEN = re.compile(r'\[([^\]]+)\]|“([^”]+)”|"([^"]+)"')


def reel_from_bank(x):
    lead, partner = x['cast'], x.get('partner')
    beats, t = [], 0.0
    for n, part in enumerate(x['parts']):
        boards, lines, speaker = [], [], ''
        pending = None
        for m in TOKEN.finditer(part):
            if m.group(1):
                pending = m.group(1).strip()
                boards.append(pending)
            else:
                q = (m.group(2) or m.group(3)).strip()
                if pending is not None and boards and boards[-1] == pending:
                    first = pending.split()[0]
                    if first in CAST:
                        speaker = first
                        if len(pending.split()) <= 1:
                            boards.pop()
                    elif len(pending.split()) <= 3 and '.' not in pending:
                        speaker = pending
                        boards.pop()
                lines.append(q)
                pending = None
        board, line = ' '.join(boards), ' '.join(lines)
        if not board and not line:
            board = part
        who = speaker if speaker in CAST else lead
        if partner and speaker == partner:
            who = partner
        dur = round(min(5.0, max(2.0, 1.3 + 0.055 * (len(board) + len(line)))) + (1.0 if n == len(x['parts']) - 1 else 0), 1)
        beat = {'start': round(t, 1), 'end': round(t + dur, 1), 'cast': who, 'shot': 'medium' if n == 0 else 'close',
                'motion': 'pop' if n == 0 else 'push', 'sfx': 'pop' if n == 0 else 'tick'}
        if board:
            beat['board'] = board
        if line:
            beat['line'] = line
            beat['speaker'] = speaker or who
        beats.append(beat)
        t += dur
    cast = sorted({b['cast'] for b in beats}, key=CAST.index)
    return {'hook': x['title'], 'cover_text': x['title'], 'cover_cast': cast, 'beats': beats, 'caption': x.get('aside', '')}


def post_from_bank(x):
    cast, partner = x['cast'], x.get('partner')
    portrait = 'pair' if partner else 'auto'  # auto: expression, pose and layout chosen from the words (post_art.py)
    if x['fmt'] == 'Carousel':
        slides = [{'lines': [p], 'portrait': portrait} for p in x['parts']]
    else:
        slides = [{'lines': x['parts'], 'portrait': portrait}]
        if x.get('pose') and not partner:
            slides[0]['scene'] = x['pose']  # drawn by `daily.py art` so the picture shows the joke
    who = SPECIES.get(cast, 'the zoo crew') + (f' and {SPECIES[partner]}' if partner in SPECIES else '')
    alt = f'{who[0].upper() + who[1:]}, with the text: ' + ' / '.join(x['parts'])
    for sl in slides:
        sl['mood'] = x.get('mood')
    spec = {'cast': cast, 'mood': x.get('mood'), 'slides': slides, 'caption': x.get('aside', ''), 'alt': alt[:480]}
    if partner:
        spec['pair'] = [cast, partner]
    return spec


COVER_TODO = 'WRITE A THEME TITLE'


def bundle_spec(srcs):
    """Several single images in one carousel. Five get a cover slide; two run back to back."""
    slides, alts, ids = [], [], []
    for x in srcs:
        spec = x.get('spec') or post_from_bank(x)
        for sl in spec['slides']:
            sl = dict(sl)
            sl.setdefault('cast', x['cast'] if x['cast'] in CAST else spec.get('cast'))
            sl.setdefault('mood', x.get('mood'))
            if spec.get('pair'):
                sl.setdefault('pair', spec['pair'])
            slides.append(sl)
        alts.append(spec.get('alt', ''))
        ids.append(x['id'])
    if len(srcs) >= 3:
        slides.insert(0, {'title': COVER_TODO, 'lines': [f'{len(srcs)} animals. {len(srcs)} problems.'], 'portrait': 'crew'})
    first = srcs[0]
    return {'id': '+'.join(ids), 'title': ' / '.join(x.get('title', '') for x in srcs), 'lead': first['cast'],
            'cast': first['cast'] if first['cast'] in CAST else 'Leo', 'slides': slides,
            'caption': '', 'alt': f'{len(slides)}-slide carousel. ' + ' Next: '.join(a for a in alts if a)[:900],
            'bundle_note': 'Write one caption for the whole carousel and a cover title if there is a cover slide.'}


def scaffold(date, force=False):
    folder = AUTO / 'days' / date
    sched = load(AUTO / 'schedule.json', {'days': {}})
    queue = {x['id']: x for x in (load(AUTO / 'queue.json') or {'items': build()})['items']}
    want = counts_for(date)
    plan = sched['days'].get(date, {'reels': ['NEW'] * want['reel'], 'posts': ['NEW'] * want['post']})
    items = []
    for kind, key in (('reel', 'reels'), ('post', 'posts')):
        for i, ident in enumerate(plan[key], 1):
            name = f'{kind}_{i}.json'
            if isinstance(ident, list):
                srcs = [queue[j] for j in ident]
                items.append({'slot': name, 'id': '+'.join(ident), 'kind': kind, 'bundle': ident, 'source': srcs})
                if (folder / name).exists() and not force:
                    continue
                save(folder / name, bundle_spec(srcs))
                continue
            src = queue.get(ident)
            items.append({'slot': name, 'id': ident, 'kind': kind, 'source': src})
            if (folder / name).exists() and not force:
                continue
            if ident == 'NEW' or not src:
                spec = {'TODO': f'Write a brand-new {kind} here. See automation/DAILY_RUN.md, step 4.', 'id': 'NEW'}
            else:
                spec = dict(src.get('spec') or (reel_from_bank(src) if kind == 'reel' else post_from_bank(src)))
                spec.update(id=ident, title=src.get('title', ''), lead=src['cast'])
                if src.get('pose'):
                    spec['pose_note'] = src['pose']
            if kind == 'reel':
                from studio.delivery import DIRECTION
                spec.setdefault('direction', dict.fromkeys(DIRECTION, ''))
            save(folder / name, spec)
    save(folder / 'plan.json', {'date': date, 'items': items})
    print('scaffolded', folder)


# ---------------------------------------------------------------- render, check, done
def specs(folder):
    return sorted(folder.glob('reel_*.json')) + sorted(folder.glob('post_*.json'))


def check(date):
    folder, bad = AUTO / 'days' / date, []
    for f in specs(folder):
        s = load(f)
        if s.get('TODO'):
            bad.append(f'{f.name}: still a TODO')
            continue
        if not str(s.get('caption', '')).strip():
            bad.append(f'{f.name}: caption is empty')
        if f.name.startswith('post') and not str(s.get('alt', '')).strip():
            bad.append(f'{f.name}: alt text is empty')
        if hashtags_for(s).count('#') + str(s.get('caption', '')).count('#') > MAX_HASHTAGS:
            bad.append(f'{f.name}: more than {MAX_HASHTAGS} hashtags; Instagram may refuse the post')
        if f.name.startswith('reel'):
            import zoo_render
            from studio.delivery import creative
            try:
                zoo_render.validate_reel(s)
                creative(s)
            except (ValueError,TypeError,IndexError,KeyError) as exc:
                bad.append(f'{f.name}: {exc}')
        if f.name.startswith('reel') and not s.get('hook'):
            bad.append(f'{f.name}: hook text is empty')
    for b in bad:
        print('NOT READY', b)
    if not specs(folder):
        bad.append('no specs')
        print('NOT READY no specs in', folder)
    return not bad


def render(date):
    import zoo_render as zr
    folder = AUTO / 'days' / date
    from studio.delivery import seal
    (folder/'render_check.json').unlink(missing_ok=True)
    if not check(date):
        return False
    out = folder / 'out'
    out.mkdir(parents=True, exist_ok=True)
    notes = [f'THE UNFILTERED ZOO · {date}', 'Auto-posted at the times in publish_plan.json. To stop one, add HOLD: <ID> to automation/feedback.md.', '']
    problems = []
    import post_art
    art_log = AUTO / 'art_history.json'
    history = post_art.load_history(art_log, skip_prefix=f'{date}_')
    before = {c: list(v) for c, v in history.items()}
    choices = {}
    for f in specs(folder):
        s = load(f)
        if s.get('TODO'):
            problems.append(f'{f.name}: TODO, not rendered')
            continue
        stem = f'{date}_{f.stem}_{safe_id(s.get("id", "NEW"))}'
        if f.name.startswith('reel'):
            files, p, qc = zr.render_reel(s, out, stem)
            files.append(qc)
        else:
            files, p = zr.render_post(s, out, stem, history)
            choices[f.stem] = {'slides': [sl.get('_art') for sl in s.get('slides', [])], 'problems': p}
        problems += [f'{f.name}: {x}' for x in p]
        tags = hashtags_for(s, f.name.startswith('reel'))
        notes += [f'== {f.stem.upper().replace("_", " ")} · {s.get("id")} · {s.get("title", "")}',
                  'Files: ' + ', '.join(x.name for x in files if not x.name.endswith('_qc.png')),
                  '', 'Caption:', f'{s.get("caption", "").strip()}', '', tags, '']
        if s.get('alt'):
            notes += ['Alt text (Advanced settings > Accessibility):', s['alt'], '']
        if s.get('send_to'):
            notes += [f'Send target: {s["send_to"]}', '']
    (out / f'{date}_captions.txt').write_text('\n'.join(notes), encoding='utf8')
    post_art.save_history(history, art_log)
    save(folder / 'art_choices.json', {'date': date, 'posts': choices, 'history_before': before})
    for p in problems:
        print('WARNING', p)
    if not problems:
        seal(folder,specs(folder))
    print('rendered to', out)
    return not problems


def done(date, link):
    folder = AUTO / 'days' / date
    files = sorted(x.name for x in (folder / 'out').glob('*') if not x.name.endswith('_qc.png')) if (folder / 'out').exists() else []
    save(folder / 'status.json', {'date': date, 'state': 'Delivered', 'media': link, 'files': files})
    plan = load(folder / 'plan.json', {'items': []})
    ids = ', '.join(f'{x["slot"][:-5]} {x["id"]}' for x in plan['items'])
    log = AUTO / 'log.md'
    if not log.exists():
        log.write_text('# Daily delivery log\n\n| Date | Items | Media | State |\n| --- | --- | --- | --- |\n', encoding='utf8')
    rows = [r for r in log.read_text(encoding='utf8').splitlines(keepends=True) if not r.startswith(f'| {date} |')]
    state = 'Delivered · publication pending' if link.startswith('https://github.com/AnshBajpai05/unfiltered-zoo-media/tree/main/') else 'Private fallback · upload manually'
    rows.append(f'| {date} | {ids} | [media]({link}) | {state} |\n')
    log.write_text(''.join(rows), encoding='utf8')
    print('recorded', date)


def media_branch(date, branch='daily-media'):
    """Fallback delivery: commit the day's media to a separate media-only branch without touching the working tree."""
    import os, subprocess, tempfile
    out = AUTO / 'days' / date / 'out'
    from studio.delivery import ready
    files = ready(out.parent, specs(out.parent))
    if not files:
        raise SystemExit('nothing rendered for ' + date)

    def git(*args, env=None, inp=None):
        return subprocess.run(['git', *args], cwd=ROOT, env=env, input=inp, capture_output=True, text=True, check=True).stdout.strip()

    has_remote = subprocess.run(['git', 'fetch', 'origin', branch], cwd=ROOT, capture_output=True).returncode == 0
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / 'index'))
        if has_remote:
            git('read-tree', 'FETCH_HEAD', env=env)
        for f in files:
            blob = git('hash-object', '-w', str(f))
            git('update-index', '--add', '--cacheinfo', f'100644,{blob},{date}/{f.name}', env=env)
        tree = git('write-tree', env=env)
    parent = ['-p', 'FETCH_HEAD'] if has_remote else []
    commit = git('commit-tree', tree, *parent, '-m', f'Media for {date}')
    git('push', 'origin', f'{commit}:refs/heads/{branch}')
    remote = git('remote', 'get-url', 'origin').removesuffix('.git')
    remote = re.sub(r'^https://[^@/]+@', 'https://', remote)
    link = f'{remote}/tree/{branch}/{date}'
    print(link)
    return link


def art(date, limit=6):
    """Draw scene art for every slide with a scene note (pose_maker.scene). Free GPU quota; stops quietly."""
    import pose_maker
    folder = AUTO / 'days' / date
    made = 0
    for f in specs(folder):
        if not f.name.startswith('post'):
            continue
        s = load(f)
        changed = False
        for i, sl in enumerate(s.get('slides', []), 1):
            cast = sl.get('cast', s.get('cast'))
            if not sl.get('scene') or sl.get('scene_art') or cast not in CAST or made >= limit:
                continue
            dest = folder / 'art' / f'{f.stem}_{i:02}.jpg'
            if pose_maker.scene(cast, sl['scene'], dest):
                sl['scene_art'] = dest.relative_to(ROOT).as_posix()
                made += 1
                changed = True
                print('drew', dest.name, '-', sl['scene'][:70])
        if changed:
            save(f, s)
    print(made, 'scene(s) drawn. Open each one: delete any that is off-model and remove its scene_art line.')


def media_push(date):
    """Copy the day's media to the public media repo (GitHub Pages) so Instagram can fetch it. Returns the base URL."""
    import shutil, subprocess, tempfile
    out = AUTO / 'days' / date / 'out'
    from studio.delivery import ready
    files = ready(out.parent, specs(out.parent))
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / 'media'
        run = lambda *c: subprocess.run(['git', *c], cwd=repo, capture_output=True, text=True, check=True)
        subprocess.run(['git', 'clone', '--depth', '1', MEDIA_REPO, str(repo)], capture_output=True, text=True, check=True)
        (repo / date).mkdir(exist_ok=True)
        for f in files:
            shutil.copy2(f, repo / date / f.name)
        run('add', date)
        if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=repo).returncode:
            run('-c', 'user.name=Unfiltered Zoo daily', '-c', 'user.email=daily@users.noreply.github.com', 'commit', '-m', f'Media for {date}')
            run('push', 'origin', 'HEAD:main')
    return f'{MEDIA_URL}/{date}'


def deliver(date):
    """Host the media publicly, write the shuffled publish plan, record the day."""
    import random as rnd_mod
    folder, cfg = AUTO / 'days' / date, load(AUTO / 'instagram.json', {})
    existing = load(folder / 'publish_plan.json', {})
    if any(item.get('published') for item in existing.get('items', [])):
        raise SystemExit('This date already has published items. Refusing to reset publication records.')
    planned = {x['slot'].removesuffix('.json') for x in load(folder / 'plan.json', {'items': []})['items']}
    if not check(date) or not planned or {p.stem for p in specs(folder)} != planned:
        raise SystemExit(f'Expected exactly the planned specs: {sorted(planned)}.')
    from studio.delivery import ready
    ready(folder, specs(folder))
    import critic
    if any(p.name.startswith('post') for p in specs(folder)) and not critic.check(date, AUTO):
        raise SystemExit('Critic: every post needs 8.0+ and no blocker before delivery (automation/CRITIC.md).')
    try:
        base, where = media_push(date), 'public media repo'
    except Exception as e:  # keep the day deliverable even if the public host is unavailable
        print('WARNING public media push failed:', str(e)[:200])
        base, where = None, 'daily-media branch'
    link = f'https://github.com/AnshBajpai05/unfiltered-zoo-media/tree/main/{date}' if base else media_branch(date)
    slots = [f.stem for f in specs(folder)]
    order = slots[:]
    rnd_mod.Random(date).shuffle(order)
    times = cfg.get('slot_times', SLOT_TIMES)
    items, out = [], folder / 'out'
    for i, slot in enumerate(order):
        s = load(folder / f'{slot}.json')
        stem = f'{date}_{slot}_{safe_id(s.get("id", "NEW"))}'
        is_reel = slot.startswith('reel')
        media = [stem + '.mp4'] if is_reel else [stem + f'_{j:02}.jpg' for j in range(1, len(s['slides']) + 1)]
        item = {'slot': slot, 'id': s.get('id', 'NEW'), 'title': s.get('title', ''), 'type': 'reel' if is_reel else 'post',
                'at': times[i % len(times)], 'caption': s.get('caption', ''), 'alt': s.get('alt', ''),
                'hashtags': hashtags_for(s, is_reel),
                'media': [f'{base}/{m}' for m in media] if base else []}
        if is_reel and base and (out / f'{stem}_cover.jpg').exists():
            item['cover'] = f'{base}/{stem}_cover.jpg'
        items.append(item)
    save(folder / 'publish_plan.json', {'date': date, 'host': where, 'items': items})
    done(date, link)
    print('delivered', date, '->', link)
    for it in items:
        print(f'  {it["at"]} {it["slot"]} {it["id"]} ({len(it["media"])} file(s))')


def main(a):
    cmd = a[1] if len(a) > 1 else ''
    if cmd == 'media-branch':
        media_branch(a[2])
        return 0
    if cmd == 'critic':
        import critic
        return 0 if critic.check(a[2], AUTO) else 1
    if cmd == 'art':
        art(a[2])
        return 0
    if cmd == 'deliver':
        deliver(a[2])
        return 0
    if cmd == 'build':
        build()
    elif cmd == 'schedule':
        schedule(a[2] if len(a) > 2 else None)
    elif cmd == 'scaffold':
        scaffold(a[2], '--force' in a)
    elif cmd == 'render':
        return 0 if render(a[2]) else 1
    elif cmd == 'check':
        return 0 if check(a[2]) else 1
    elif cmd == 'done':
        done(a[2], a[3])
    elif cmd == 'today':
        print(today())
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
