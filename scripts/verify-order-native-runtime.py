"""Require actual net11 output, not net10 with major runtime roll-forward."""
import argparse, json, re
from pathlib import Path

def require(ok):
    if not ok:
        raise ValueError('Native .NET 11 runtime config required')

def validate(data,require_asp=False):
    require(isinstance(data,dict) and type(data.get('runtimeOptions')) is dict)
    opt=data['runtimeOptions']
    require(opt.get('tfm')=='net11.0' and opt.get('rollForward','Minor') in {'Disable','LatestPatch','Minor','LatestMinor'})
    require('includedFrameworks' not in opt and ('framework' in opt) != ('frameworks' in opt))
    values=opt.get('frameworks',[opt.get('framework')])
    require(type(values) is list and len(values) in (1,2))
    found=set()
    for f in values:
        require(type(f) is dict and set(f)=={'name','version'})
        name,version=f['name'],f['version']
        require(type(name) is str and name in {'Microsoft.NETCore.App','Microsoft.AspNetCore.App'})
        require(name not in found and type(version) is str and re.fullmatch(r'11\.[0-9]+\.[0-9]+',version))
        found.add(name)
    require('Microsoft.NETCore.App' in found)
    require(not require_asp or 'Microsoft.AspNetCore.App' in found)

def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out)
        out[k]=v
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('runtimeconfig',type=Path)
    p.add_argument('--require-asp',action='store_true')
    a=p.parse_args()
    try:
        require(a.runtimeconfig.is_file() and not a.runtimeconfig.is_symlink())
        with a.runtimeconfig.open('rb') as f:
            data=f.read(32769)
        require(len(data)<=32768)
        validate(json.loads(data,object_pairs_hook=unique),a.require_asp)
    except (OSError,ValueError,UnicodeError):
        raise SystemExit('Published or test executable did not request native .NET 11.')
