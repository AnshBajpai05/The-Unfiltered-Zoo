"""Publish the day's planned items to Instagram through the official Instagram API (Instagram Login).

    python ig_publish.py check              confirm the token works (prints the username only)
    python ig_publish.py verify DATE        check all four slots and Pages assets without publishing
    python ig_publish.py status [DATE]      show the day's publish plan and what has gone out
    python ig_publish.py due [--dry-run]    publish items whose time has come (at most 2 per run)

Needs IG_USER_ID and IG_ACCESS_TOKEN in the environment. The token is never printed.
Creator controls live in automation/feedback.md:
    AUTO-POST: OFF            stops all publishing until removed
    HOLD: Z076, 2026-12-20    skips those IDs or whole dates
Standard library only.
"""
import datetime as dt, hashlib, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUTO = ROOT / 'automation'
CONFIG = json.loads((AUTO / 'instagram.json').read_text(encoding='utf8'))
API = f'https://graph.instagram.com/{os.environ.get("IG_API_VERSION", CONFIG.get("api_version", "v27.0"))}'
MAX_PER_RUN = 2


def now_ist():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))


def load(p, default=None):
    return json.loads(p.read_text(encoding='utf8')) if p.exists() else default


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf8')


class IGError(Exception):
    pass


def call(method, path, params=None, base=API):
    token = os.environ.get('IG_ACCESS_TOKEN', '')
    url = f'{base}/{path}'
    data = None
    if method == 'GET' and params:
        url += '?' + urllib.parse.urlencode(params)
    elif params:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get('error', {})
            msg = f'{err.get("type", "")} {err.get("code", "")}: {err.get("message", "")}'.strip()
        except Exception:
            msg = f'HTTP {e.code}'
        raise IGError(msg.replace(token, '[token]') if token else msg) from None
    except urllib.error.URLError as e:
        raise IGError(f'network: {e.reason}') from None


def configured():
    missing = [k for k in ('IG_USER_ID', 'IG_ACCESS_TOKEN') if not os.environ.get(k)]
    if missing:
        print('NOT CONFIGURED: missing', ', '.join(missing), '- see automation/INSTAGRAM_SETUP.md. Nothing published.')
        return False
    return True


def token_age_warning():
    """Long-lived tokens last 60 days. Track when this token was first seen (by hash, never the token)."""
    state_p = AUTO / 'instagram_state.json'
    state = load(state_p, {})
    sha = hashlib.sha256(os.environ['IG_ACCESS_TOKEN'].encode()).hexdigest()[:12]
    today = now_ist().date().isoformat()
    if state.get('token_sha') != sha:
        state = {'token_sha': sha, 'first_seen': today}
        save(state_p, state)
    age = (dt.date.fromisoformat(today) - dt.date.fromisoformat(state['first_seen'])).days
    try:  # Refreshing extends the token; works once it is at least a day old.
        if age >= 1:
            r = call('GET', 'refresh_access_token', {'grant_type': 'ig_refresh_token', 'access_token': os.environ['IG_ACCESS_TOKEN']},
                     base='https://graph.instagram.com')
            if r.get('access_token') == os.environ['IG_ACCESS_TOKEN']:
                state['refreshed'] = today
                save(state_p, state)
    except IGError:
        pass
    if age >= 50 and state.get('refreshed') != today:
        print(f'WARNING: the Instagram token is {age} days old and expires at 60. Generate a new one (automation/INSTAGRAM_SETUP.md, step 3).')


def controls():
    text = (AUTO / 'feedback.md').read_text(encoding='utf8') if (AUTO / 'feedback.md').exists() else ''
    off = bool(re.search(r'^\s*AUTO-POST:\s*OFF\b', text, re.I | re.M))
    held = set()
    for m in re.finditer(r'^\s*HOLD:\s*(.+)$', text, re.I | re.M):
        held |= {x.strip() for x in m.group(1).split(',') if x.strip()}
    return off, held


def reachable(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30) as r:
            mime = 'video/mp4' if url.endswith('.mp4') else 'image/jpeg'
            return (r.status == 200 and r.headers.get_content_type() == mime
                    and r.headers.get('Content-Length') != '0')
    except Exception:
        return False


def wait_ready(container, limit=600):
    waited = 0
    while waited <= limit:
        st = call('GET', container, {'fields': 'status_code'}).get('status_code')
        if st in ('FINISHED', 'PUBLISHED'):
            return
        if st in ('ERROR', 'EXPIRED'):
            raise IGError(f'container {st}')
        time.sleep(20)
        waited += 20
    raise IGError('container still processing after 10 minutes')


def caption_of(item):
    tags = item.get('hashtags', '')
    return (item.get('caption', '').strip() + ('\n\n' + tags if tags else ''))[:2200]


def publish(item, dry=False):
    uid = os.environ.get('IG_USER_ID', 'IG_USER_ID')
    ai = {'is_ai_generated': 'true'} if CONFIG.get('is_ai_generated') else {}
    cap = caption_of(item)
    if dry:
        print(f'DRY RUN would publish {item["slot"]} {item["id"]} as {item["type"]} with {len(item["media"])} file(s)')
        return {'media_id': 'dry-run'}
    if item['type'] == 'reel':
        params = {'media_type': 'REELS', 'video_url': item['media'][0], 'caption': cap, 'share_to_feed': 'true', **ai}
        if item.get('cover'):
            params['cover_url'] = item['cover']
        container = call('POST', f'{uid}/media', params)['id']
    elif len(item['media']) == 1:
        params = {'image_url': item['media'][0], 'caption': cap, **ai}
        if item.get('alt'):
            params['alt_text'] = item['alt'][:1000]
        container = call('POST', f'{uid}/media', params)['id']
    else:
        children = [call('POST', f'{uid}/media', {'image_url': u, 'is_carousel_item': 'true'})['id'] for u in item['media'][:20]]
        for c in children:
            wait_ready(c, 120)
        container = call('POST', f'{uid}/media', {'media_type': 'CAROUSEL', 'children': ','.join(children), 'caption': cap, **ai})['id']
    wait_ready(container)
    media_id = call('POST', f'{uid}/media_publish', {'creation_id': container})['id']
    # Publication succeeded even if Instagram delays the permalink.
    try:
        link = call('GET', media_id, {'fields': 'permalink'}).get('permalink', '')
    except (IGError, OSError, ValueError):
        print('Permalink unavailable. Keeping the published media ID.')
        link = ''
    return {'media_id': media_id, 'permalink': link}


def plan_for(date):
    return AUTO / 'days' / date / 'publish_plan.json'


def due(dry=False):
    if not dry and not configured():
        return 0
    off, held = controls()
    if off:
        print('AUTO-POST is OFF in automation/feedback.md. Nothing published.')
        return 0
    if not dry:
        token_age_warning()
    now = now_ist()
    done_any, failures = 0, 0
    for date in sorted({(now - dt.timedelta(days=1)).date().isoformat(), now.date().isoformat()}):
        p = plan_for(date)
        plan = load(p)
        if not plan:
            continue
        for item in plan['items']:
            if item.get('published') or done_any >= MAX_PER_RUN:
                continue
            at = dt.datetime.fromisoformat(f'{date}T{item["at"]}')
            if at > now.replace(tzinfo=None):
                continue
            if date in held or item['id'] in held or any(i in held for i in item['id'].split('+')):
                item['skipped'] = 'held by creator'
                print(f'HELD {date} {item["slot"]} {item["id"]}')
                continue
            if not item.get('media'):
                item['skipped'] = 'no public media (delivery fell back to the private branch)'
                print(f'SKIPPED {item["slot"]} {item["id"]}: no public media to publish')
                continue
            missing = [u for u in item['media'] + ([item['cover']] if item.get('cover') else []) if not reachable(u)]
            if missing:
                print(f'WAITING {item["slot"]} {item["id"]}: media not reachable yet ({len(missing)} file(s)); will retry next run')
                continue
            try:
                res = publish(item, dry)
                if not dry:
                    item['published'] = {**res, 'at': now.isoformat(timespec='minutes')}
                    item.pop('last_error', None)
                    item.pop('skipped', None)
                    save(p, plan)
                print(f'{"WOULD PUBLISH" if dry else "PUBLISHED"} {date} {item["slot"]} {item["id"]} {res.get("permalink", "")}')
                done_any += 1
            except IGError as e:
                failures += 1
                item['last_error'] = str(e)[:300]
                print(f'FAILED {date} {item["slot"]} {item["id"]}: {e}')
        if not dry:
            save(p, plan)
    if not done_any and not failures:
        print('Nothing due right now.')
    return 1 if failures else 0


def verify(date):
    """Read-only delivery check, independent of Instagram credentials and due times."""
    from concurrent.futures import ThreadPoolExecutor
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        raise IGError('Expected YYYY-MM-DD')
    plan = load(plan_for(date), {})
    items = plan.get('items', [])
    folder = plan_for(date).parent
    expected = {p.stem for p in folder.glob('*.json') if re.fullmatch(r'(reel|post)_\d+', p.stem)}
    ats = [it.get('at', '') for it in items]
    if (plan.get('date') != date or not items or len(items) != len(expected) or
            {it.get('slot') for it in items} != expected or
            len(set(ats)) != len(ats) or not all(re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', a) for a in ats)):
        raise IGError('Plan is missing or has incorrect slots or times')
    root = f'https://anshbajpai05.github.io/unfiltered-zoo-media/{date}/'
    urls = []
    for it in items:
        slot = it['slot']
        spec = load(plan_for(date).parent / (slot + '.json'), {})
        reel = slot.startswith('reel')
        if (not it.get('id') or it['id'] != spec.get('id') or
                it.get('type') != slot.split('_')[0] or
                not it.get('caption', '').strip() or it['caption'] != spec.get('caption')):
            raise IGError('Check ID, caption and format for ' + slot)
        stem = root + date + '_' + slot + '_' + re.sub(r'[^A-Za-z0-9_-]+', '_', it['id'])
        media = ([stem + '.mp4'] if reel else
                 [stem + f'_{i:02}.jpg' for i in range(1, len(spec.get('slides', [])) + 1)])
        if not media or it.get('media') != media or (reel and it.get('cover') != stem + '_cover.jpg'):
            raise IGError('Check media, slide count and cover for ' + slot)
        urls.extend(media)
        if reel:
            urls.append(it['cover'])
    for delay in (0, 5, 15, 30, 60):
        if delay:
            print('Waiting for Pages:', len(urls), 'file(s)')
            time.sleep(delay)
        with ThreadPoolExecutor(max_workers=4) as pool:
            urls = [url for url, ok in zip(urls, pool.map(reachable, urls)) if not ok]
        if not urls:
            print('Verified four planned slots and all media headers. No Instagram requests.')
            return status(date)
    for url in urls:
        print('Unavailable or wrong content type:', url)
    return 1


def status(date=None):
    date = date or now_ist().date().isoformat()
    plan = load(plan_for(date))
    if not plan:
        print('No publish plan for', date)
        return 0
    for it in plan['items']:
        state = 'published ' + it['published'].get('permalink', '') if it.get('published') else it.get('skipped') or it.get('last_error') or 'waiting'
        print(f'{it["at"]}  {it["slot"]:7} {it["type"]:8} {it["id"]:30} {state}')
    return 0


def check():
    if not configured():
        return 1
    me = call('GET', 'me', {'fields': 'user_id,username,account_type'})
    print(f'OK: @{me.get("username")} ({me.get("account_type")})')
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    try:
        if a and a[0] == 'due':
            sys.exit(due('--dry-run' in a))
        if len(a) == 2 and a[0] == 'verify':
            sys.exit(verify(a[1]))
        if a and a[0] == 'status':
            sys.exit(status(a[1] if len(a) > 1 else None))
        if a and a[0] == 'check':
            sys.exit(check())
    except IGError as e:
        print('FAILED:', e)
        sys.exit(1)
    print(__doc__)
    sys.exit(2)
