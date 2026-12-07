#!/usr/bin/env python3
"""Maakt het PUBLIEKE weekbestand (format 'advizor-weekly', schema 1) voor de Week-pagina van de app.

Invoer (uit het claude.ai-dashboard "TradingView weekly"):
  --weekly  tv-weekly.json  (schema 2: weeks, topics, views, feeds, markets, themes, theme_notes, calls)
  --scores  scores.json     (lijst van rijen uit data/tvw/scores, alleen de data-velden)
  --house   house.json      (lijst van rijen uit data/tvw/house, met hun id)
Uitvoer: --out data.json

Privacy: het bestand komt in een PUBLIEKE repository. Daarom
  - gaan alleen meningen van anderen, trackrecords, slotkoersen, thema's en huisvisies mee;
  - valt topics.note weg (die beschrijft wat het voor Joris' portefeuille betekent);
  - stopt het script met een fout als er nog persoonlijke formuleringen in staan (zie DENY).
Persoonlijke rijen (holdings, profile, plan, voice, options, watch, advice) leest dit script nooit.
"""
import argparse, json, re, sys, datetime as dt

DENY = re.compile(r"\b(Joris|your (?:ETFs?|funds?|portfolio|plan|holdings|US funds|MSCI|EM|rules?|weights?|positions?)|of your|jouw|je (?:ETF|fonds|portefeuille|plan))\b", re.I)
KEEP = {
    'weeks': ['week', 'start', 'end', 'label', 'title', 'doc_url', 'lead', 'method'],
    'topics': ['week', 'key', 'topic_id', 'topic', 'order', 'lean', 'bull', 'bear', 'lead'],
    'views': ['week', 'key', 'topic_id', 'topic', 'expert', 'profile_url', 'followers', 'followers_label', 'kind', 'ep', 'why', 'subject', 'label', 'stance', 'fresh', 'as_of', 'view'],
    'feeds': ['week', 'key', 'feed', 'topic', 'url', 'copied', 'copied_label'],
    'markets': ['week', 'key', 'market_id', 'market', 'close', 'unit', 'decimals', 'as_of', 'source', 'url'],
    'themes': ['id', 'topic_id', 'topic', 'title', 'status', 'opened', 'summary'],
    'theme_notes': ['week', 'key', 'theme_id', 'note'],
    'calls': ['week', 'key', 'view_key', 'expert', 'profile_url', 'topic_id', 'market_id', 'market', 'direction', 'label', 'target', 'stop', 'ref', 'horizon_weeks', 'note'],
    'scores': ['author', 'name', 'kind', 'followers_label', 'profile_url', 'markets', 'posts', 'checked', 'right', 'hits', 'stops', 'score_100', 'weight', 'status', 'status_label', 'note', 'audited'],
    'house': ['id', 'group', 'source', 'kind', 'stance', 'title', 'as_of', 'as_of_label', 'url', 'view', 'checked'],
}

def pick(rows, keys):
    return [{k: r.get(k) for k in keys if k in r} for r in rows]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--weekly', required=True); ap.add_argument('--scores', required=True); ap.add_argument('--house', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--now', default=None)
    a = ap.parse_args()
    w = json.load(open(a.weekly, encoding='utf-8'))
    if w.get('schema') not in (1, 2): sys.exit('onbekend schema in ' + a.weekly)
    scores = json.load(open(a.scores, encoding='utf-8')); house = json.load(open(a.house, encoding='utf-8'))
    out = {'format': 'advizor-weekly', 'schema': 1,
           'generatedAt': a.now or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'source': 'TradingView weekly (claude.ai dashboard), public part only'}
    for k in ['weeks', 'topics', 'views', 'feeds', 'markets', 'themes', 'theme_notes', 'calls']:
        out[k] = pick(w.get(k) or [], KEEP[k])
    out['scores'] = pick(scores, KEEP['scores']); out['house'] = pick(house, KEEP['house'])
    if not out['weeks']: sys.exit('geen weken')
    out['weeks'].sort(key=lambda x: x['week'], reverse=True)
    # privacycontrole
    hits = []
    for k, rows in out.items():
        if not isinstance(rows, list): continue
        for r in rows:
            for f, v in r.items():
                if isinstance(v, str) and DENY.search(v): hits.append('%s.%s (%s): %s' % (k, f, r.get('key') or r.get('id') or r.get('author'), v[:120]))
                if isinstance(v, list):
                    for x in v:
                        if isinstance(x, str) and DENY.search(x): hits.append('%s.%s: %s' % (k, f, x[:120]))
    if hits:
        sys.exit('PERSOONLIJKE FORMULERING in het publieke bestand, niets geschreven:\n' + '\n'.join(hits))
    txt = json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False)
    open(a.out, 'w', encoding='utf-8').write(txt + '\n')
    print('ok', a.out, len(txt), 'bytes;', {k: len(v) for k, v in out.items() if isinstance(v, list)})

if __name__ == '__main__':
    main()
