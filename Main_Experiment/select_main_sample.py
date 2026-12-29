import json, random, sys, hashlib
from pathlib import Path
from ids import PILOT_IDS

REPOS = ['issues.apache.org', 'issues.redhat.com', 'jira.spring.io', 'jira.atlassian.com']
GROUPS = [(r, g) for r in REPOS for g in ('candidate', 'non-candidate')]

SAMPLE_SIZE = 200
RANDOM_SEED = 42

def records(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return json.load(f, strict=False)

def main(paths):
    out = Path('Main_Sample')
    if out.exists():
        sys.exit('Main_Sample already exists. Use a fresh working folder.')
        
    if len(paths)!=8 or len(PILOT_IDS)!=48:
        sys.exit('Expected eight exports and 48 unique pilot IDs.')

    rng = random.Random(RANDOM_SEED)
    fields = None
    selected, pools, seen = [], [], set()

    for (repo, group), name in zip(GROUPS, paths):
        path = Path(name)
        eligible_entries = []
        n = excluded = 0

        for i,row in enumerate(records(path), 1):
            if not isinstance(row, dict) or not row:
                sys.exit(f'{path}, record {i}: expected a nonempty JSON object')
            
            if fields is None:
                fields = set(row)
            
            if fields != row.keys():
                sys.exit(f'{path}, record {i}: inconsistent fields {fields ^ row.keys()}')
            
            uid = row.get('issue_id')
            if row.get('repo_name')!=repo or type(uid) not in (str, int) or not str(uid).strip():
                sys.exit(f'{path}, row {i}: expected {repo} and a valid issue_id')
            
            key = repo, str(uid).strip()
            if key in seen:
                sys.exit(f'Duplicate or overlapping issue {key} in {path}')
            
            seen.add(key)
            if key in PILOT_IDS:
                excluded += 1
                continue
            
            n += 1
            eligible_entries.append(row)
        
        print(repo, group, 'eligible', n, 'pilot excluded', excluded)

        # Verify that exactly six pilot issues were excluded per file.
        if excluded != 6:
            sys.exit(f'Expected 6 pilot exclusions in {path}, found {excluded}.')

        if n < SAMPLE_SIZE:
            sys.exit(f'Insufficient eligible records in {path}')
        
        with path.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        
        pools.append(dict(repo=repo, group=group, file=path.name, sha256=digest, eligible=n, pilot_excluded=excluded, selected=SAMPLE_SIZE))
        
        selected.extend((row, group) for row in rng.sample(eligible_entries, SAMPLE_SIZE))
        
        del eligible_entries
    
    if PILOT_IDS - seen:
        sys.exit(f'Check exports. Missing {len(PILOT_IDS - seen)} pilot IDs from original pools.')

    keys = {(r['repo_name'], str(r['issue_id']).strip()) for r, _ in selected}
    if len(keys) != 1600 or keys & PILOT_IDS:
        sys.exit('Failed sample integrity check.')

    rng.shuffle(selected)
    audit = dict(seed=RANDOM_SEED, python=sys.version, pools=pools, selections=[[r['repo_name'], r['issue_id'], g] for r, g in selected])
    out.mkdir()

    for filename, data in [('sampling.json', audit), ('final_entries.json', [r for r, g in selected])]:
        with (out/filename).open('x',encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
    
    print('Saved 1,600 unique issues in Main_Sample/final_entries.json. Excluded all 48 pilot issues.')

if __name__=='__main__':
    main(sys.argv[1:])
