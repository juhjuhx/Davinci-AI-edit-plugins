#!/usr/bin/env python3
"""Non-destructive single-source MAW / Resolve bridge; Python 3.10+ stdlib."""
import argparse
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import urlopen

VERSION = '1.13.0'
ASSETS = {
    ('Linux','x86_64'): ('MAW-Linux-x86_64-v1.13.0.AppImage','d94d483b6e64c3261967de7fe2b45157fdd0d935b2993bac8749f141de084328'),
    ('Windows','AMD64'): ('MAW-Windows-x64-v1.13.0.zip','da27e460e623b39198c7c0300b4e1700d02f65e57a00698d0362901154ba0114'),
    ('Darwin','arm64'): ('MAW-macOS-arm64-v1.13.0.zip','bc62bc24602643af9c99bcbfa72ee6346716244a9097a8d8e1c194c55dd52b2c'),
}
HOME = Path(os.environ.get('SMART_AROLL_HOME', str(Path.home()/'.smart-aroll-maw')))

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def write_json(path,data):
    path=Path(path)
    fd,name=tempfile.mkstemp(dir=path.parent,prefix='.tmp-')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2)
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def new_job(root,media):
    media=Path(media).resolve(strict=True)
    if not media.is_file(): raise ValueError('Media must be a file')
    digest=sha(media)
    job=Path(root)/('aroll-'+uuid.uuid4().hex)
    job.mkdir(parents=True,exist_ok=False)
    write_json(job/'job.json',{'schema':1,'maw_version':VERSION,'source':str(media),'sha256':digest})
    return job

def media_path(url):
    if not isinstance(url,str): raise ValueError('Invalid media path')
    if re.match(r'^[A-Za-z]:[/\\]',url): return Path(url).resolve()
    u=urlsplit(url)
    if u.scheme=='file' and u.netloc in ('','localhost'):
        p=unquote(u.path)
        if os.name=='nt' and re.match(r'^/[A-Za-z]:',p): p=p[1:]
        return Path(p).resolve()
    if not u.scheme and Path(url).is_absolute(): return Path(url).resolve()
    raise ValueError('Only absolute local media references are supported')

def seconds(t):
    v,r=t['value'],t['rate']
    if type(v) not in (int,float) or type(r) not in (int,float) or not math.isfinite(v) or not math.isfinite(r) or r<=0: raise ValueError('Invalid rational time')
    return v/r

def bounds(r):
    s,d=seconds(r['start_time']),seconds(r['duration'])
    if s<0 or d<=0: raise ValueError('Invalid source range')
    return s,s+d

STAMP=re.compile(r'^(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})$')
def stamp(t):
    m=STAMP.fullmatch(t.strip())
    if not m: raise ValueError('Invalid SRT timestamp')
    h,mn,s,ms=map(int,m.groups());return h*3600+mn*60+s+ms/1000

def check_srt(path,total):
    raw=Path(path).read_text(encoding='utf-8-sig').strip()
    if not raw: raise ValueError('Empty SRT')
    count=0;last=-1
    for block in re.split(r'\n\s*\n',raw):
        lines=block.splitlines()
        if len(lines)<3 or not lines[0].strip().isdigit() or lines[1].count('-->')!=1: raise ValueError('Invalid SRT block')
        a,z=map(stamp,lines[1].split('-->'))
        if a<last or z<=a or z>total+1/60+0.001: raise ValueError('SRT time outside cut timeline or out of order')
        if not any(t.strip() for t in lines[2:]): raise ValueError('Empty cue')
        last=a;count+=1
    return count

def validate(job,otio,srt):
    job=Path(job).resolve(); manifest=read_json(job/'job.json'); media=Path(manifest['source']).resolve(strict=True)
    if manifest['schema']!=1 or manifest['maw_version']!=VERSION or sha(media)!=manifest['sha256']: raise ValueError('Source or manifest changed')
    if Path(otio).suffix.lower()!='.otio' or Path(srt).suffix.lower()!='.srt': raise ValueError('Choose OTIO and SRT')
    x=read_json(otio)
    if x.get('OTIO_SCHEMA')!='Timeline.1' or not x.get('metadata',{}).get('moy',{}).get('removed_gaps_ms'): raise ValueError('Export using MAW remove-gaps option; full/no-cut export not accepted')
    tracks=x['tracks']['children']; baseline=None;video=0;audio=0
    for track in tracks:
        kind=track['kind']
        if kind not in ('Video','Audio'): raise ValueError('Unsupported track')
        video+=kind=='Video';audio+=kind=='Audio'
        if video>1: raise ValueError('Disable sticker/overlay tracks for P0')
        ranges=[]
        for clip in track['children']:
            if clip['OTIO_SCHEMA']!='Clip.2' or clip.get('enabled') is False or clip.get('effects'): raise ValueError('Unsupported clip type/effect')
            ref=clip['media_references'][clip['active_media_reference_key']]
            if ref['OTIO_SCHEMA']!='ExternalReference.1' or media_path(ref['target_url'])!=media: raise ValueError('Media reference mismatch; proxy relink not yet supported')
            a,z=bounds(clip['source_range']);lo,hi=bounds(ref['available_range'])
            if a<lo-1e-7 or z>hi+1e-7 or (ranges and a<ranges[-1][1]-1e-7): raise ValueError('Source range outside media or overlaps')
            ranges.append((a,z))
        if not ranges: raise ValueError('Empty track')
        if baseline is None: baseline=ranges
        elif ranges!=baseline: raise ValueError('Audio/video ranges differ')
    if not baseline or video!=1 or not audio: raise ValueError('P0 requires a video with audio')
    total=sum(z-a for a,z in baseline)
    return {'duration_seconds':round(total,9),'clips_per_track':len(baseline),'video_tracks':video,'audio_tracks':audio,'subtitle_cues':check_srt(srt,total),'otio_sha256':sha(otio),'srt_sha256':sha(srt),'source_sha256':manifest['sha256']}

def import_job(project,job,otio,srt):
    job=Path(job); receipt=job/'import_receipt.json'; pending=job/'import_pending.json'
    if receipt.exists() or pending.exists(): raise ValueError('Already imported or uncertain import; reconcile manually')
    report=validate(job,otio,srt)
    name='Smart A-Roll '+job.name[-12:]
    # Persist intent before calling external side effect; no retry on uncertain result.
    with pending.open('x',encoding='utf-8') as f: json.dump({'timeline':name,'validation':report},f)
    snapshot=job/'import_snapshot';snapshot.mkdir(exist_ok=False)
    saved_otio=snapshot/'cut.otio';saved_srt=snapshot/'cut.srt'
    shutil.copyfile(otio,saved_otio);shutil.copyfile(srt,saved_srt)
    if sha(saved_otio)!=report['otio_sha256'] or sha(saved_srt)!=report['srt_sha256']:
        raise RuntimeError('Export changed during snapshot; reconcile pending receipt')
    timeline=project.GetMediaPool().ImportTimelineFromFile(str(saved_otio.resolve()),{'timelineName':name,'importSourceClips':True})
    if not timeline: raise RuntimeError('Resolve returned no timeline; inspect project and pending receipt before retry')
    write_json(receipt,{'state':'IMPORT_RETURNED_TIMELINE_NEEDS_REAL_QA','timeline':name,'subtitle_file':str(saved_srt.resolve()),'validation':report})
    pending.unlink()
    return timeline

def transcribe_args(media,job,maw,source=None,provider=None,allow_cloud=False):
    media=str(Path(media).resolve()); job=Path(job).resolve()
    if provider:
        if not allow_cloud: raise ValueError('Cloud ASR needs explicit opt-in')
        if provider not in ('qwen','soniox','doubao','moss','tencent','openai'): raise ValueError('Unsupported provider')
        return [str(maw),'--provider',provider,'-i',media,'-o',str(job/'raw.srt'),str(job/'raw.mosp')]
    if not source: raise ValueError('Use Launcher local ASR, or supply prepared MAW source root')
    return ['uv','run','--no-sync','python','-m','maw.asr.local',media,'--engine','firered','--device','cpu','--no-model-tag','-o',str(job/'raw.srt'),'--json','--no-html']

def start_maw(maw):
    exe=Path(maw).resolve(strict=True)
    if exe.is_dir() and exe.suffix=='.app' and sys.platform=='darwin': return subprocess.Popen(['open',str(exe)])
    if not exe.is_file(): raise ValueError('Choose MAW executable')
    return subprocess.Popen([str(exe)],cwd=exe.parent)

def install_asset(dest):
    key=(platform.system(),platform.machine())
    if key not in ASSETS: raise ValueError('Unsupported platform; choose a verified upstream asset manually')
    name,digest=ASSETS[key];dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);target=dest/name
    if target.exists():
        if sha(target)!=digest: raise ValueError('Existing asset hash mismatch; no overwrite')
        return target
    url=f'https://github.com/Moyf/moys-asr-workflow/releases/download/v{VERSION}/{name}'
    fd,tmp=tempfile.mkstemp(dir=dest,prefix='.download-')
    try:
        with os.fdopen(fd,'wb') as f,urlopen(url,timeout=60) as response: shutil.copyfileobj(response,f)
        if sha(tmp)!=digest: raise ValueError('Download SHA256 mismatch')
        if target.exists(): raise ValueError('Concurrent download; no overwrite')
        os.replace(tmp,target)
        if target.suffix=='.AppImage': target.chmod(0o700)
        return target
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def utility_dir():
    if sys.platform=='win32': return Path(os.environ['APPDATA'])/'Blackmagic Design/DaVinci Resolve/Support/Fusion/Scripts/Utility'
    if sys.platform=='darwin': return Path.home()/'Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility'
    return Path.home()/'.local/share/DaVinciResolve/Fusion/Scripts/Utility'

def install_bridge(target,maw):
    exe=Path(maw).resolve(strict=True); target=Path(target);target.mkdir(parents=True,exist_ok=True);out=target/'Smart A-Roll MAW.py'
    if out.exists() and sha(out)!=sha(__file__): raise ValueError('Existing script differs; back up manually before upgrade')
    HOME.mkdir(parents=True,exist_ok=True)
    write_json(HOME/'config.json',{'maw':str(exe)})
    if not out.exists(): shutil.copy2(__file__,out)
    return out

def resolve_ui():
    import tkinter as tk
    from tkinter import filedialog,messagebox
    root=tk.Tk();root.withdraw()
    try:
        obj=globals().get('resolve')
        if obj is None and globals().get('bmd') is not None:
            obj=globals()['bmd'].scriptapp('Resolve')
        if obj is None:
            import DaVinciResolveScript as dvr
            obj=dvr.scriptapp('Resolve')
        project=obj.GetProjectManager().GetCurrentProject() if obj else None
        if not project: raise RuntimeError('No active Resolve project')
        action=messagebox.askyesnocancel('Smart A-Roll MAW','Yes: start a new job\nNo: import reviewed OTIO/SRT\nCancel: exit')
        if action is None:return
        if action:
            pool=project.GetMediaPool();selected=pool.GetSelectedClips() or [] if hasattr(pool,'GetSelectedClips') else []
            if isinstance(selected,dict): selected=list(selected.values())
            if len(selected)>1:raise ValueError('Select only one source clip')
            media=selected[0].GetClipProperty('File Path') if selected else filedialog.askopenfilename(title='Select original source')
            if not media:return
            maw=read_json(HOME/'config.json')['maw'];job=new_job(HOME/'jobs',media)
            start_maw(maw)
            messagebox.showinfo('Job created',f'Original: {media}\nJob: {job}\nUse local ASR in MAW. Save reviewed MOSP, cut OTIO and cut SRT into this job folder.')
        else:
            job=filedialog.askdirectory(title='Choose job folder')
            if not job:return
            otio=filedialog.askopenfilename(initialdir=job,filetypes=[('OTIO','*.otio')]);srt=filedialog.askopenfilename(initialdir=job,filetypes=[('SRT','*.srt')]) if otio else ''
            if not otio or not srt:return
            if not messagebox.askyesno('Confirm','Import reviewed OTIO as a NEW timeline? Existing timeline will not be edited.'):return
            import_job(project,job,otio,srt)
            messagebox.showinfo('Imported; QA required',f'Import returned a timeline. Place {job}/import_snapshot/cut.srt at the new timeline start and check relink, fps, audio, and subtitles. Receipt: {job}')
    except Exception as e:messagebox.showerror('Smart A-Roll',str(e))
    finally:root.destroy()

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('download');a.add_argument('--dest',default=str(HOME/'upstream'))
    a=sub.add_parser('install');a.add_argument('--maw',required=True);a.add_argument('--utility-dir',default=str(utility_dir()))
    a=sub.add_parser('new');a.add_argument('media');a.add_argument('--root',default=str(HOME/'jobs'));a.add_argument('--maw')
    a=sub.add_parser('validate');a.add_argument('job');a.add_argument('otio');a.add_argument('srt')
    a=sub.add_parser('transcribe');a.add_argument('job');a.add_argument('--source');a.add_argument('--maw');a.add_argument('--provider');a.add_argument('--allow-cloud',action='store_true')
    a=sub.add_parser('editor');a.add_argument('job');a.add_argument('mosp');a.add_argument('--maw',required=True);a.add_argument('--port',type=int,default=8250)
    a=sub.add_parser('resolve')
    args=p.parse_args()
    if args.command=='download':print(install_asset(args.dest))
    elif args.command=='install':print(install_bridge(args.utility_dir,args.maw))
    elif args.command=='new':
        print(new_job(args.root,args.media));
        if args.maw:start_maw(args.maw)
    elif args.command=='validate':print(json.dumps(validate(args.job,args.otio,args.srt),ensure_ascii=False,indent=2))
    elif args.command=='transcribe':
        job=Path(args.job).resolve();media=read_json(job/'job.json')['source']
        if any(job.glob('raw.*')):raise ValueError('Raw output already exists; create a new job')
        if sha(media)!=read_json(job/'job.json')['sha256']:raise ValueError('Source changed')
        if args.provider and not args.maw:raise ValueError('--maw is required with provider')
        cmd=transcribe_args(media,job,args.maw,args.source,args.provider,args.allow_cloud)
        subprocess.run(cmd,cwd=args.source if not args.provider else Path(args.maw).resolve().parent,check=True)
        if not all((job/n).is_file() and (job/n).stat().st_size for n in ('raw.srt','raw.mosp')):raise RuntimeError('Missing ASR output; inspect upstream naming')
        print(job/'raw.mosp')
    elif args.command=='editor':
        if not 1<=args.port<=65535:raise ValueError('Invalid port')
        media=read_json(Path(args.job)/'job.json')['source'];subprocess.run([str(Path(args.maw).resolve(strict=True)),'--server','--port',str(args.port),str(Path(args.mosp).resolve(strict=True)),'--media',media],check=True)
    elif args.command=='resolve':resolve_ui()

if __name__=='__main__':
    if Path(__file__).name=='Smart A-Roll MAW.py':resolve_ui()
    else:
        try:main()
        except Exception as exc:print(f'ERROR: {exc}',file=sys.stderr);sys.exit(1)
