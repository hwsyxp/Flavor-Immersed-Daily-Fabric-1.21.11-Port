from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射';dev.mkdir(exist_ok=True)
libcache=work/'gradle-cache/caches/modules-2/files-2.1'
cp=os.pathsep.join(str(p.resolve()) for p in [dev,*[next(libcache.rglob(k+'-*.jar')) for k in ('mapping-io','tiny-remapper')],*src.glob('asm*.jar')])
run(jbin/'javac',['-cp',cp,'-d',dev,src/'RemapDev.java'])
def launch(args):
 result=subprocess.run([jbin/'java','-Xmx3G','-cp',cp,'RemapDev',*map(str,args)],capture_output=True)
 if result.returncode:raise RuntimeError(result.stderr.decode('utf8','replace')[-1800:])
for n in ['intermediary','yarn']:
 (dev/(n+'.tiny')).write_bytes(zipfile.ZipFile(src/(n+'.jar')).read('mappings/mappings.tiny'))
launch(['map',dev/'intermediary.tiny',src/'mappings.txt',dev/'yarn.tiny',dev/'all.tiny'])
# Yarn supplies names incrementally. Fill unlabelled members from intermediary, preserving enclosing classes.
rows=[line.split('\t') for line in (dev/'all.tiny').read_text('utf8').splitlines()]
classes={row[1]:row for row in rows if row[0]=='c'}
def named(obf):
 row=classes[obf]
 if row[4]:return row[4]
 inter=row[2] or obf
 if '$' in obf and obf.rsplit('$',1)[0] in classes:
  row[4]=named(obf.rsplit('$',1)[0])+'$'+inter.rsplit('$',1)[-1]
 else:row[4]=inter
 return row[4]
for obf in classes:named(obf)
for row in rows:
 if len(row)>=7 and row[:2] in (['','m'],['','f']) and not row[-1]:row[-1]=row[-3] or row[3]
(dev/'all.tiny').write_text('\n'.join('\t'.join(row) for row in rows)+'\n','utf8')
print((dev/'all.tiny').open(encoding='utf8').readline())
for ns in ['mojang','intermediary','yarn']:
 output=dev/('mc-'+ns+'.jar')
 if not output.exists() or not zipfile.is_zipfile(output):launch(['remap',dev/'all.tiny','official',ns,src/'client.jar',output])
# Merge actual development dependencies once, including nested Fabric API modules.
with zipfile.ZipFile(dev/'deps-intermediary.jar','w') as out:
 seen=set()
 def collect(b):
  with zipfile.ZipFile(io.BytesIO(b)) as srcjar:
   for n in srcjar.namelist():
    if n.endswith('.class') and n not in seen and not n.startswith('META-INF/'):
     seen.add(n);out.writestr(n,srcjar.read(n))
    elif n.startswith('META-INF/jars/') and n.endswith('.jar'):collect(srcjar.read(n))
 for n in old.namelist():
  if n.startswith('mods/') and any(k in n.lower() for k in ['fabric-api-','lithostitched-','terrablender-','just-enough-items','jei-','cloth-config','farmersdelight']):collect(old.read(n))

for ns in ['mojang','yarn']:
 launch(['remap',dev/'all.tiny','intermediary',ns,dev/'deps-intermediary.jar',dev/('deps-'+ns+'.jar'),dev/'mc-intermediary.jar'])


