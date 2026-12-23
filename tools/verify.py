# SPDX-License-Identifier: GPL-3.0-only
"""Verify this specific 1.2.5 port, including both archive layouts."""
import argparse
import json
from pathlib import Path
import struct
import zipfile

from build import ROOT, MOD, PREFIX, STEM, check, verify_assets


def get(b,p):return struct.unpack_from('<I',b,p)[0]
def signed(b,p):return struct.unpack_from('<i',b,p)[0]
def source(path):
    b=path.read_bytes()
    base=28+20*get(b,24)
    h=base+12+get(b,base+4)
    soft=get(b,h+12)
    n,p=struct.unpack_from('<II',b,h)
    nm=[]
    for _ in range(n):
        length=get(b,p)
        nm.append(b[p+4:p+3+length].decode())
        p+=8+length
    h+=36+get(b,h+16)
    n,p=struct.unpack_from('<II',b,h)
    imports=[]
    for j in range(n):
        k=p+40*j+20
        name=nm[get(b,k)]
        if get(b,k+4):name+='_'+str(get(b,k+4)-1)
        imports.append(name)
    return b,nm,imports,soft
def extract(b,nm,imports,soft=None):
    data={}
    for prop,kind in [('mTechTier','Int'),('mTimeToComplete','Float'),('mManufactoringDuration','Float'),('mVariablePowerConsumptionConstant','Float'),('mVariablePowerConsumptionFactor','Float'),('mHiddenUntilDependenciesMet','Bool'),('mProducedIn','Array'),('mProduct','Array'),('mIngredients','Array'),('mSchematics','Array'),('mRecipes','Array'),('mResearchTrees','Map'),('mType','Enum')]:
        if prop not in nm:continue
        sig=struct.pack('<QQ',nm.index(prop),nm.index(kind+'Property'))
        k=b.rfind(sig)
        if k<0:continue
        k+=24
        if kind=='Float': value=struct.unpack_from('<f',b,k+1)[0]
        if kind=='Int': value=get(b,k+1)
        if kind=='Bool':value=bool(b[k])
        if kind=='Enum':value=nm[get(b,k+9)]
        if kind=='Map':
            value={imports[-1-signed(b,k+25)]:nm[get(b,k+29)]}
        if kind=='Array':
            k+=9
            count=get(b,k)
            k+=4
            if prop in ['mSchematics','mRecipes']:
                value=[imports[-1-signed(b,k+4*j)] for j in range(count)]
            elif prop=='mProducedIn':
                if soft is not None:k=soft+20*get(b,k)
                value=nm[get(b,k)]+'.'+nm[get(b,k+8)]
            else:
                k+=49
                value=[]
                for j in range(count):
                    check(nm[get(b,k)]=='ItemClass' and nm[get(b,k+29)]=='Amount','ItemAmount')
                    value.append([imports[-1-signed(b,k+25)],get(b,k+54)])
                    k+=66
        data[prop]=value
    return data
def names(b,c):
    n=get(b,c)
    lens=struct.unpack_from('>'+str(n)+'H',b,c+16+8*n)
    a=c+16+10*n
    result=[]
    for l in lens:
        result.append(b[a:a+l].decode())
        a+=l
    return result

def zen(b):
    nm=names(b,72+20*get(b,68))
    pos=get(b,48)
    pkgs=names(b,pos)
    offset=pos+16+len(pkgs)*10+get(b,pos+4)
    for i in range(len(pkgs)):
        num=get(b,offset+4*i)
        if num:pkgs[i]+="_"+str(num-1)
    imports=[]
    for k in range(get(b,28),get(b,32),8):
        idx=get(b,k+4)
        imports.append(pkgs[idx&0x3fffffff].split('/')[-1]+'_C' if idx>>30==2 else None)
    return nm[get(b,8)],extract(b[get(b,4):],nm,imports),pkgs

def index(b):
    """Full directory paths in Windows IoStore v8."""
    check(b[16]==8 and b[80]&8 and not b[80]&2,'Unknown game index')
    p=get(b,20)+22*get(b,24)+4*(get(b,84)+get(b,96))+get(b,28)*get(b,32)+get(b,36)*get(b,40)
    if b[80]&4:p+=4+2*get(b,p)+20*get(b,28)
    def string():
        nonlocal p
        length=signed(b,p)
        p+=4
        n=length if length>=0 else -2*length
        s=b[p:p+n].decode('utf-8' if length>=0 else 'utf-16le')
        p+=n
        return s.rstrip('\0')
    def table(fmt):
        nonlocal p
        n=get(b,p)
        p+=4
        end=p+n*struct.calcsize(fmt)
        rows=list(struct.iter_unpack(fmt,b[p:end]))
        p=end
        return rows
    root=string()
    dirs=table('<4i')
    files=table('<3i')
    count=get(b,p)
    p+=4
    labels=[string() for _ in range(count)]
    found=set()
    pending=[(0,root)]
    seen=set()
    while pending:
        i,parent=pending.pop()
        check(i not in seen,'Repeated directory')
        seen.add(i)
        name,child,sibling,j=dirs[i]
        here=parent+(labels[name]+'/' if name>=0 else '')
        if child>=0:pending.append((child,here))
        if sibling>=0:pending.append((sibling,parent))
        while j>=0:
            label,j,_=files[j]
            found.add(here+labels[label])
    return found

def unpack(path, prefix, expected):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        check(len(names) == len(expected) and set(names) == {prefix + f for f in expected}, "File list")
        check(z.testzip() is None, "ZIP CRC")
        return {f: z.read(prefix + f) for f in expected}


def audit(folder, game=None):
    verify_assets()
    desc = MOD + ".uplugin"
    loose = [desc, "LICENSE", "Resources/Icon128.png", "NOTICE.txt", "Config/"+MOD+".ini"]
    stem = PREFIX + MOD + STEM
    expected = loose + [stem+x for x in (".pak",".utoc",".ucas")]
    data = unpack(folder/(MOD+".zip"), "Windows/", expected)
    for name in loose:
        check(data[name] == (ROOT/name).read_bytes(), "Source file mismatch " + name)
    descriptor = json.loads(data[desc])
    version = descriptor["SemVersion"]
    check(version == descriptor["VersionName"] == "1.2.5", "Version")
    check(descriptor["Version"] == int(version.split(".")[0]), "Major version")
    check(descriptor["Plugins"] == [{"Name":"SML","Enabled":True,"SemVersion":"^3.12.1"}], "Dependency")
    manual = unpack(folder/(MOD+"-"+version+"-Windows.zip"), MOD+"/", expected)
    check(manual == data, "Different release payloads")
    toc = data[stem+".utoc"]
    cas = data[stem+".ucas"]
    # Compare the three embedded config entries following the asset registry.
    pak = data[stem+".pak"]
    offset = 53+4086
    for ini in ("AccessTransformers.ini","Alpakit.ini","PluginSettings.ini"):
        content = (ROOT/"Config"/ini).read_bytes()
        check(pak[offset+53:offset+53+len(content)] == content, "Config mismatch " + ini)
        offset += 53+len(content)
    source_data={}
    for path in (ROOT/'Content').rglob('*.uasset'):
        pkg='/'+MOD+'/'+path.relative_to(ROOT/'Content').with_suffix('').as_posix()
        source_data[pkg]=extract(*source(path))
    found=set()
    paths=set()
    for i in range(7):
        k=320+12*i
        p=int.from_bytes(toc[k:k+5],'little')
        size=int.from_bytes(toc[k+5:k+8],'little')
        b=cas[p:p+size]
        name,data,imports=zen(b)
        check(data==source_data[name],f'{name} {data} != {source_data[name]}')
        found.add(name)
        paths.update(imports)
        if 'mProducedIn' in data: paths.add(data['mProducedIn'].split('.')[0])
    check(found==set(source_data) and len(found)==7,"Missing packages")
    check(all(p in found for p in paths if p.startswith('/AutoArtifactsContd/')),"Internal reference")
    if game:
        docs=json.loads((game/'CommunityResources/Docs/en-US.json').read_text(encoding='utf-16'))
        utoc=(game/'FactoryGame/Content/Paks/FactoryGame-Windows.utoc').read_bytes()
        gameset=index(utoc)
        for p in sorted(paths):
            if p.startswith('/Game/'):
                check(('../../../FactoryGame/Content/'+p[6:]+'.uasset') in gameset,'Not in game directory index '+p)
        classes={x['ClassName'] for group in docs for x in group['Classes']}
        for data in source_data.values():
            if 'mProducedIn' not in data:continue
            check(data['mProducedIn'].split('.')[1] in classes,'Machine')
            for name,_ in data['mIngredients']+data['mProduct']:
                check(name in classes or name=='LiquifiedAPM_C',name)
    print(json.dumps(dict(properties=source_data,references=sorted(paths)),indent=2,sort_keys=True))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--game',type=Path)
    args=parser.parse_args()
    audit(args.folder,args.game)
