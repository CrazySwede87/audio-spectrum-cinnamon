#!/usr/bin/python3
"""Audio Spectrum 2.0. Installation and migration for single-instance Cinnamon applets."""
import datetime, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from gi.repository import Gio
HERE=Path(__file__).resolve().parent
OLD='audio-spectrum@crazyswede'
GH='audio-spectrum-github@CrazySwede87'
def xdg(name,default):
    path=Path(os.environ.get('XDG_'+name+'_HOME') or Path.home()/default)
    if not path.is_absolute(): raise ValueError('Expected an absolute XDG path')
    return path
APPS=xdg('DATA','.local/share')/'cinnamon/applets'
CFG=xdg('CONFIG','.config')/'cinnamon/spices'
STATE=xdg('STATE','.local/state')/'audio-spectrum'
PRIVATE=Path.home()/'.local/lib/audio-spectrum/cava'
def read(p):
    data=json.loads(p.read_text(encoding='utf-8'))
    if not isinstance(data,dict): raise ValueError('Invalid JSON object: '+str(p))
    return data
def write(p,data):
    p.write_text(json.dumps(data,indent=4,ensure_ascii=False)+'\n',encoding='utf-8')
def version(path):
    if not path: return None
    try:
        r=subprocess.run([str(path),'-v'],capture_output=True,timeout=4)
        if r.returncode: raise ValueError
        data=re.sub(rb'\x1b\]0;[^\x07]*\x07', b'', r.stdout+b'\n'+r.stderr)
        m=re.search(rb'(?im)^(?:cava\s+)?v?(\d+)\.(\d+)(?:\.\d+)?', data.strip())
        if m: return tuple(map(int,m.groups()))
    except (OSError,subprocess.TimeoutExpired,ValueError): pass
    if str(path) in ('/usr/bin/cava','/bin/cava') and shutil.which('dpkg-query'):
        s=subprocess.run(['dpkg-query','-W','-f=${Version}','cava'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout
        m=re.match(rb'(?:\d+:)?(\d+)\.(\d+)',s)
        if m: return tuple(map(int,m.groups()))
    return None
def profile(uuid):
    return CFG/uuid/(uuid+'.json')
def find_profile(uuid):
    for p in (profile(uuid),Path.home()/'.cinnamon/configs'/uuid/(uuid+'.json')):
        if p.is_file(): return p
    return None
def migrate(schema,previous,from13=False,engine=None):
    raw=schema.read_bytes()
    target=json.loads(raw)
    for k,item in target.items():
        if 'default' not in item: continue
        old=previous.get(k,{})
        v=old.get('value',item['default'])
        if item['type']=='spinbutton' and (type(v) not in [int,float] or not item['min']<=v<=item['max']):
            raise ValueError('Invalid saved number: '+k)
        options=(target['skin_picker'] if k=='skin' else item).get('options')
        if options and v not in options.values():
            if str(v) in options.values(): v=str(v)
            else: raise ValueError('Unknown saved option: '+k)
        if type(item['default']) is bool and type(v) is not bool:
            raise ValueError('Invalid saved switch: '+k)
        item['value']=v
    if from13 and 'sensitivity' in previous:
        # v1.3 had one gain. Preserve it in its original engine profile.
        name=engine or 'modern'
        target['cava_profile']['value']=name
        target[name+'_sensitivity']['value']=target['sensitivity']['value']
    # Cinnamon uses this exact schema identifier. Its ordinary upgrade check
    # otherwise discards spinbutton values equal to the allowed endpoints.
    target['__md5__']=hashlib.md5(raw,usedforsecurity=False).hexdigest()
    return target
def entries(rows,uuid):
    return [i for i,row in enumerate(rows) if len(row.split(':'))>=5 and row.split(':')[3].lstrip('!')==uuid]
def swap(rows,old,new):
    result=list(rows)
    ids=entries(rows,old)
    if len(ids)>1 or entries(rows,new): raise ValueError('Conflicting panel entries. No migration attempted.')
    for i in ids:
        parts=rows[i].split(':')
        parts[3]=('!' if parts[3].startswith('!') else '')+new
        result[i]=':'.join(parts)
    return result
class Panel:
    def __init__(self):
        if not Gio.SettingsSchemaSource.get_default().lookup('org.cinnamon',True):
            raise RuntimeError('No Cinnamon settings schema.')
        self.settings=Gio.Settings.new('org.cinnamon')
    def get(self):
        return list(self.settings.get_strv('enabled-applets'))
    def put(self,before,after):
        if self.get()!=before: raise RuntimeError('Panel changed during installation.')
        if not self.settings.set_strv('enabled-applets',after): raise RuntimeError('Could not write panel.')
        Gio.Settings.sync()
        if self.get()!=after: raise RuntimeError('Panel setting did not persist.')
    def check(self,uuid,reload):
        base=['gdbus','call','--session','--dest','org.Cinnamon','--object-path','/org/Cinnamon','--method']
        if reload:
            subprocess.run(base+['org.Cinnamon.ReloadXlet',uuid,'APPLET'],timeout=12,check=True)
        for _ in range(24):
            out=subprocess.check_output(base+['org.Cinnamon.GetRunningXletUUIDs','applet'],timeout=5,text=True)
            if "'"+uuid+"'" in out or "'!"+uuid+"'" in out: return
            time.sleep(.25)
        raise RuntimeError('Cinnamon did not register the panel entry.')
def ensure_target(path,uuid):
    if path.is_symlink(): raise ValueError('Refusing to replace symlink: '+str(path))
    if path.exists():
        m=read(path/'metadata.json')
        if m.get('uuid')!=uuid or str(m.get('version')) != '2.0':
            raise ValueError('Unrecognized or newer target: '+str(path))
def install(panel,engine):
    uuid=GH
    source=HERE/GH
    target=APPS/GH
    ensure_target(target,GH)
    metadata=read(source/'metadata.json')
    if metadata.get('uuid')!=GH or metadata.get('version')!='2.0':
        raise ValueError('Unexpected applet identity or version.')
    rows=panel.get()
    newrows=list(rows)
    migrating=False
    if entries(rows,OLD):
        if entries(rows,GH): raise ValueError('Both GitHub editions are active. Resolve this in Applets first.')
        if not (APPS/OLD/'metadata.json').is_file(): raise ValueError('Missing old installation. Check your panel.')
        newrows=swap(rows,OLD,GH)
        migrating=True
    active=bool(entries(newrows,uuid))
    existing=find_profile(uuid)
    sourcecfg=existing
    origin=uuid
    # Never overlay old settings on an existing destination profile.
    if not existing and not target.exists():
        sourcecfg=find_profile(OLD)
        if sourcecfg:
            origin=OLD
    if (origin==OLD or migrating) and (APPS/OLD/'metadata.json').is_file():
        prior=read(APPS/OLD/'metadata.json')
        if prior.get('uuid')!=OLD or str(prior.get('version'))!='1.3':
            raise ValueError('Only GitHub v1.3 is supported for automatic migration.')
    if migrating and (existing or target.exists()):
        raise ValueError('Existing GitHub v2.0 profile and active v1.3. Neither profile was replaced.')
    dest=profile(uuid)
    if dest.is_symlink() or dest.parent.is_symlink(): raise ValueError('Unexpected link in settings path.')
    previous=sourcecfg.read_bytes() if sourcecfg else None
    settings=None
    if sourcecfg:
        if origin==OLD and engine is None: engine=previous_engine()
        settings=migrate(source/'settings-schema.json',read(sourcecfg),origin==OLD,engine)
    APPS.mkdir(parents=True,exist_ok=True)
    backup=Path(tempfile.mkdtemp(prefix=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=STATE))
    print('Backup:',backup)
    write(backup/'panel.json',dict(before=rows,after=newrows,uuid=uuid))
    if target.exists(): shutil.copytree(target,backup/'previous-applet',symlinks=True)
    if sourcecfg: (backup/'input.json').write_bytes(previous)
    if dest.exists(): shutil.copy2(dest,backup/'previous-settings.json')
    # Also capture inactive v1.3 installations when importing their settings.
    if migrating or origin==OLD:
        if (APPS/OLD).is_dir(): shutil.copytree(APPS/OLD,backup/OLD,symlinks=True)
        if previous is not None: (backup/(OLD+'.json')).write_bytes(previous)
    with tempfile.TemporaryDirectory(dir=APPS,prefix='.as-stage-') as tmp:
        stage=Path(tmp)/uuid
        saved=Path(tmp)/'old'
        shutil.copytree(source,stage)
        if sourcecfg and sourcecfg.read_bytes()!=previous: raise RuntimeError('Settings changed. Retry with settings closed.')
        if find_profile(uuid)!=existing or (dest.exists() and dest!=existing):
            raise RuntimeError('Destination profile changed. Retry with settings closed.')
        if target.exists() and not (backup/'previous-applet').is_dir():
            raise RuntimeError('Destination applet appeared during installation. Please retry.')
        if panel and panel.get()!=rows: raise RuntimeError('Panel changed. Retry.')
        catalogs = []
        import gettext
        for lang in ('fr', 'es'):
            relative = Path(lang)/'LC_MESSAGES'/(GH+'.mo')
            src = HERE/'locale'/relative
            with src.open('rb') as stream:
                gettext.GNUTranslations(stream)
            dst = Path.home()/'.local/share/locale'/relative
            if dst.is_symlink():
                raise ValueError('Unexpected translation link: '+str(dst))
            prior = dst.read_bytes() if dst.exists() else None
            if prior is not None:
                (backup/(lang+'.mo')).write_bytes(prior)
            catalogs.append((dst, src.read_bytes(), prior))
        updated = []
        installed=wrote=attempted=False
        try:
            if target.exists(): target.rename(saved)
            stage.rename(target)
            installed=True
            if settings:
                dest.parent.mkdir(parents=True,exist_ok=True)
                atomic(dest,json.dumps(settings,ensure_ascii=False,indent=4).encode())
                wrote=True
            for dst, data, prior in catalogs:
                dst.parent.mkdir(parents=True, exist_ok=True)
                atomic(dst, data)
                updated.append((dst, prior))
            if migrating:
                attempted=True
                panel.put(rows,newrows)
            if active:
                panel.check(uuid,not migrating)
        except BaseException:
            # Resolve the panel first. Never remove the files of a referenced UUID.
            if attempted:
                try:
                    current=panel.get()
                    if entries(current,GH) and not entries(current,OLD):
                        # Preserve moves and unrelated changes made during setup.
                        panel.put(current,swap(current,GH,OLD))
                    current=panel.get()
                    if entries(current,GH):
                        raise RuntimeError('The panel still references v2.0.')
                except Exception as error:
                    message=('Could not verify panel recovery. Both versions were kept. '
                             'Open Applets, remove the GitHub v2.0 panel entry and add v1.3 '
                             'if needed. Saved panel layout: '+str(backup/'panel.json'))
                    print(message,error,file=sys.stderr)
                    raise RuntimeError(message) from error
                # Cinnamon may create settings before registration finishes.
                # Preserve them outside the live profile so a retry is possible.
                if not existing and not wrote:
                    created=find_profile(uuid)
                    if created and not created.is_symlink() and not created.parent.is_symlink():
                        shutil.move(str(created),str(backup/'new-profile.json'))
            for dst, prior in reversed(updated):
                try:
                    if prior is None:
                        dst.unlink(missing_ok=True)
                    else:
                        atomic(dst, prior)
                except OSError as error:
                    print('Could not restore translation:', dst, error, file=sys.stderr)
            if installed: target.rename(stage)
            if saved.exists(): saved.rename(target)
            if wrote:
                if backup and (backup/'previous-settings.json').exists():
                    atomic(dest,(backup/'previous-settings.json').read_bytes())
                elif dest.exists(): dest.unlink()
            if active and not migrating and target.exists():
                try: panel.check(uuid,True)
                except Exception as error:
                    print('Files restored. Could not reload the previous applet:',error,file=sys.stderr)
            raise
    print('Installed:',uuid,'| settings:',origin if settings else 'new','| panel:', 'active' if active else 'unchanged')
    if migrating: print('The original v1.3 files remain installed and inactive.')
    return backup
def atomic(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    try: os.replace(f.name,path)
    finally: Path(f.name).unlink(missing_ok=True)
def previous_engine():
    # v1.3 tried the private executable first, even before CAVA 1.0.
    v=version(PRIVATE) or version(shutil.which('cava'))
    return 'legacy' if v and v<(0,8) else 'modern'
def ask(text):
    if shutil.which('zenity') and (os.getenv('DISPLAY') or os.getenv('WAYLAND_DISPLAY')):
        code=subprocess.run(['zenity','--question','--no-markup','--title=Audio Spectrum 2.0','--width=460','--text',text]).returncode
        if code not in (0,1): raise RuntimeError('Could not open dialog')
        return code==0
    return input(text+' [y/N] ').strip().lower() in ('y','yes','j','ja')
def main():
    if len(sys.argv)!=1:
        raise ValueError('This installer takes no arguments.')
    if os.getuid()==0: raise RuntimeError('Run as your regular desktop user, without sudo.')
    os.umask(0o077)
    STATE.mkdir(parents=True,exist_ok=True)
    with (STATE/'install.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        panel=Panel()
        rows=panel.get()
        message='Install Audio Spectrum 2.0 (GitHub)? If GitHub v1.3 is active, its panel entry will switch to v2.0. Its original files will remain. Spices is unaffected.'
        if not ask(message+' Close applet settings first. A backup will be made.'): return
        if entries(rows,OLD) and (entries(rows,GH) or find_profile(GH) or (APPS/GH).exists()):
            raise ValueError('Both GitHub profiles exist. Close the older panel instance and retry.')
        engine=previous_engine()
        if PRIVATE.exists() and (version(PRIVATE) or (0,0))<(1,0):
            if not ask('The existing private CAVA could not be verified as 1.0 or later. Leave it untouched and continue with system CAVA?'): return
        if not PRIVATE.exists() and not PRIVATE.is_symlink() and (version(shutil.which('cava')) or (0,0))<(1,0):
            if ask('Build a private CAVA 1.0.0? If your system already provides CAVA 0.10.7, you can skip this step. This downloads its source and may install build dependencies using the package manager. Decline to continue with the system version.'):
                subprocess.run(['bash',str(HERE/'build-private.sh')],check=True)
        if panel.get()!=rows: raise RuntimeError('Panel changed. Retry with settings closed.')
        backup=install(panel,engine)
        if shutil.which('zenity') and (os.getenv('DISPLAY') or os.getenv('WAYLAND_DISPLAY')):
            subprocess.run(['zenity','--info','--no-markup','--title=Audio Spectrum','--text','Audio Spectrum 2.0 installed. If inactive, add it in Applets. Backup: '+str(backup)])
if __name__=='__main__':
    try: main()
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError,EOFError,KeyboardInterrupt) as e:
        msg='Installation stopped. '+str(e)
        print(msg,file=sys.stderr)
        if shutil.which('zenity') and (os.getenv('DISPLAY') or os.getenv('WAYLAND_DISPLAY')):
            subprocess.run(['zenity','--error','--no-markup','--text',msg])
        sys.exit(1)
