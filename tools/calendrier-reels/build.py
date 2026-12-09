#!/usr/bin/env python3
"""Calendrier alterné des réels DBR : étoiles (jours impairs) et métier (jours pairs).

Construit une page d'artefact avec les vidéos déjà produites (jouables) et les légendes.

  python3 tools/calendrier-reels/build.py --out /home/user/calendrier-reels-out

Lit :
- tools/reel-kpi/objections/calendrier.json : ordre des réels étoiles (slug d'objection) ;
- tools/reel-kpi/metiers/planning.json : planning daté des réels métier ;
- /mnt/project-files/a-publier/<date>-objection-*/ et <date>-kpi-metier-*/ : reel*.mp4, cover*.jpg, legendes.md.
Écrit dans --out : index.html, videos/<date>.mp4, covers/<date>.jpg et files.json (liste à passer à publish_files).
Republier : publish_files avec slug et base_version (get_artifact), fichiers de files.json.
"""
import argparse, datetime, glob, html, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'https://daily-business-review.com/punchlines/'
START = datetime.date(2026, 12, 7)  # premier jour de l'alternance (étoiles)


RAW = 'https://raw.githubusercontent.com/elpatron943/dbr-visuel-insta/claude/project-thread-1iuah9'


def load(p, default=None):
    try:
        return json.load(open(p, encoding='utf-8'))
    except FileNotFoundError:
        return default


def latest(folder, pattern):
    files = glob.glob(os.path.join(folder, pattern))
    return max(files, key=os.path.getmtime) if files else None


def legendes(path):
    if not path or not os.path.exists(path):
        return {}
    out, cur = {}, None
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^##\s+(.+?)\s*$', line)
        if m:
            cur = m.group(1); out[cur] = ''
        elif cur:
            out[cur] += line
    return {k: v.strip() for k, v in out.items() if v.strip()}


def produced(apub, date, kind):
    key = 'objection' if kind == 'etoiles' else 'kpi-metier'
    for folder in sorted(glob.glob(os.path.join(apub, f'{date}-*'))):
        if key in os.path.basename(folder):
            mp4 = latest(folder, 'reel*.mp4')
            if mp4:
                return folder, mp4, latest(folder, 'cover*.jpg'), legendes(os.path.join(folder, 'legendes.md'))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--apublier', default=os.path.join(HERE, '..', '..', 'a-publier'))  # dossier du dépôt : les boutons Télécharger pointent vers ces fichiers
    ap.add_argument('--jours', type=int, default=42, help='jours affichés en détail après aujourd’hui')
    a = ap.parse_args()
    objs = load(os.path.join(HERE, 'objections.json'), {})
    phases = load(os.path.join(HERE, 'phases.json'), {})
    cal = load(os.path.join(ROOT, 'tools/reel-kpi/objections/calendrier.json'), [])
    plan = load(os.path.join(ROOT, 'tools/reel-kpi/metiers/planning.json'), [])

    days = []
    # Avant l'alternance : réels déjà produits (pilotes du 6/12).
    for folder in sorted(glob.glob(os.path.join(a.apublier, '2026-12-06-*'))):
        name = os.path.basename(folder)
        kind = 'etoiles' if 'objection' in name else 'metier' if 'kpi-metier' in name else None
        if kind:
            days.append({'date': '2026-12-06', 'kind': kind, 'pilot': True, 'name': name})
    # Étoiles : ordre du calendrier, posé sur les jours impairs à partir du 7/12.
    et = sorted([e for e in cal if e['date'] >= str(START)], key=lambda e: e['date'])
    for i, e in enumerate(et):
        d = START + datetime.timedelta(days=2 * i)
        o = objs.get(e['slug'], {'t': e['slug'], 'ph': '', 'h': ''})
        days.append({'date': str(d), 'kind': 'etoiles', 'slug': e['slug'], 'title': o['t'], 'phase': phases.get(o['ph'], ''),
                     'hidden': o['h'], 'link': f"{SITE}{e['slug']}/#niveaux"})
    for p in plan:
        days.append({'date': p['date'], 'kind': 'metier', 'title': p['metier'], 'direction': p['direction'],
                     'say': p['accroche_client'], 'objection': p['objection'], 'kpi': p['kpi']['nom'],
                     'kv': p['kpi']['valeur'].replace('|', ' '), 'kt': p['kpi']['objectif'],
                     'q': p['question_5_etoiles'], 'link': p['lien_niveaux'], 'article': p['lien_article']})

    out = a.out
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'videos')); os.makedirs(os.path.join(out, 'covers'))
    files = []
    for d in days:
        if d.get('pilot'):
            folder = os.path.join(a.apublier, d['name'])
            mp4, cov = latest(folder, 'reel*.mp4'), latest(folder, 'cover*.jpg')
            res = (folder, mp4, cov, legendes(os.path.join(folder, 'legendes.md'))) if mp4 else None
            first = open(os.path.join(folder, 'legendes.md'), encoding='utf-8').readline() if os.path.exists(os.path.join(folder, 'legendes.md')) else ''
            d['title'] = first.lstrip('# ').strip() or d['name']
        else:
            res = produced(a.apublier, d['date'], d['kind'])
        if not res:
            continue
        folder, mp4, cov, leg = res
        tag = f"{d['date']}-{d['kind']}"
        k = 2
        while os.path.exists(os.path.join(out, 'videos', tag + '.mp4')):  # deux dossiers le même jour
            tag, k = f"{d['date']}-{d['kind']}-{k}", k + 1
        shutil.copy(mp4, os.path.join(out, 'videos', tag + '.mp4')); d['video'] = f'videos/{tag}.mp4'
        files.append(d['video'])
        if cov:
            shutil.copy(cov, os.path.join(out, 'covers', tag + '.jpg')); d['cover'] = f'covers/{tag}.jpg'
            files.append(d['cover'])
        d['leg'] = leg
        d['folder'] = os.path.basename(folder)
        # réel refait au nouveau format QCM (Tony, 9/12) : le titre vient de legendes.md
        lp = os.path.join(folder, 'legendes.md')
        first = open(lp, encoding='utf-8').readline() if os.path.exists(lp) else ''
        if first.startswith('# Nouveau format'):
            d['nouveau'] = True
            d['title'] = first.split(':', 1)[1].strip()
            for key in ('say', 'kpi', 'kv', 'kt', 'q', 'direction', 'phase', 'hidden') + (('link',) if d['kind'] == 'metier' else ()):
                d.pop(key, None)
        # liens de téléchargement directs (fichiers du dépôt, servis en pièce jointe par GitHub)
        base = f"{RAW}/a-publier/{d['folder']}/"
        d['dl_video'] = base + os.path.basename(mp4)
        if cov:
            d['dl_cover'] = base + os.path.basename(cov)
    days.sort(key=lambda d: (d['date'], d['kind']))
    tpl = open(os.path.join(HERE, 'page.html'), encoding='utf-8').read()
    data = json.dumps({'days': days, 'jours': a.jours, 'built': datetime.datetime.now().strftime('%d/%m/%Y %H:%M')},
                      ensure_ascii=False).replace('</', '<\\/')
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/null', data))
    files.insert(0, 'index.html')
    json.dump([{'as': f, 'path': os.path.join(out, f)} for f in files], open(os.path.join(out, 'files.json'), 'w'), indent=1)
    print(f"{len(days)} jours, {sum(1 for d in days if d.get('video'))} vidéos, sortie {out}")


if __name__ == '__main__':
    main()
