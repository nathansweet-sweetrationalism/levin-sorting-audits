#!/usr/bin/env python3
"""Download pinned data as bytes, compare Git blob identities, never execute it."""
import json
import urllib.request
from urllib.parse import urlsplit
from audit import ROOT, sources, require, git_blob, FISH


def fetch(item):
    url=item['url']
    u=urlsplit(url)
    require(u.scheme=='https' and u.hostname=='raw.githubusercontent.com','Unexpected source host')
    req=urllib.request.Request(url,headers={'User-Agent':'deterministic-claim-audit/0.2.0','Accept-Encoding':'identity'})
    with urllib.request.urlopen(req,timeout=45) as response:
        require(urlsplit(response.geturl()).scheme=='https' and urlsplit(response.geturl()).hostname=='raw.githubusercontent.com','Unexpected redirect')
        data=response.read(20_000_001)
    require(len(data)<=20_000_000,'Source exceeds safety bound')
    require(git_blob(data)==item['git_blob_sha1'],'Downloaded Git blob mismatch: '+url)
    return data


def project_fish(x):
    return {'hypotheses':x['hypotheses'],'per_species':[[r['species'],r['tau'],r['BDmax_over_SL']['err_full30_cal'],r['BDmax_over_SL']['err_nearest_cal'],r['BDmax_over_SL']['err_consensus_cal']] for r in x['per_species'] if r['tau']<50 and 'BDmax_over_SL' in r]}


def main():
    m=sources(); checked=[]
    for path,item in sorted(m['files'].items()):
        data=fetch(item)
        if path==FISH:
            local=json.loads((ROOT/item['projection']).read_text(encoding='utf-8'))
            require(project_fish(json.loads(data))==local,'Online fish projection differs from bundled fixture')
        else:
            require(data==(ROOT/item['local']).read_bytes(),'Online full source differs from bundle: '+path)
        checked.append(path)
    print(json.dumps({'upstream_commit':m['commit'],'verified_full_blobs':checked,'fish_projection_matches_full_blob':True},indent=2,sort_keys=True))


if __name__=='__main__':
    main()
