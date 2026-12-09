from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射'
import tempfile
project=work/'FID'
root=project/'src/main'
dest=P('产物')
dest.mkdir(exist_ok=True)
cache=work/'gradle-cache/caches/modules-2/files-2.1'
libs=[dev/'fabric-access-mojang.jar',dev/'mc-mojang.jar',dev/'deps-mojang.jar',src/'Loader.jar',src/'annotations.jar',*sorted((work/'目标类库').glob('*.jar'))]
remapper=os.pathsep.join(str(p.resolve()) for p in [dev,*[next(cache.rglob(k+'-*.jar')) for k in ('mapping-io','tiny-remapper')],*src.glob('asm*.jar')])
def archive(target,content):
    with zipfile.ZipFile(target,'w') as z:
        for name,data in sorted(content.items()):
            info=zipfile.ZipInfo(name,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
with tempfile.TemporaryDirectory(prefix='build-',dir=project) as folder:
    build=P(folder);classes=build/'classes';classes.mkdir()
    sources=sorted((root/'java').rglob('*.java'))
    args=['-proc:none','-encoding','UTF-8','--release','21','-classpath',os.pathsep.join(map(str,libs)),'-d',str(classes),*map(str,sources)]
    argfile=build/'javac.args'
    argfile.write_text('\n'.join('"'+v.replace('\\','/')+'"' for v in args),'utf8')
    subprocess.run([jbin/'javac','-J-Duser.language=en','-J-Dfile.encoding=UTF-8','@'+str(argfile)],check=True)
    archive(build/'named.jar',{p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')})
    run(jbin/'java',['-cp',remapper,'RemapDev','remap',dev/'all.tiny','mojang','intermediary',build/'named.jar',build/'production.jar',*libs])
    with zipfile.ZipFile(build/'production.jar') as jar:content={n:jar.read(n) for n in jar.namelist() if n.endswith('.class')}
    for p in (root/'resources').rglob('*'):
        if p.is_file():content[p.relative_to(root/'resources').as_posix()]=p.read_bytes()
    metadata=json.loads(content['fabric.mod.json'])
    target=dest/(metadata['id']+'-'+metadata['version']+'-fabric.jar')
    archive(build/'final.jar',content)
    with zipfile.ZipFile(build/'final.jar') as jar:
        assert jar.testzip() is None
        for n,d in content.items():assert jar.read(n)==d
    (build/'final.jar').replace(target)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    print(target,len(content),digest)
    (report/'烟火烹饪模块构建.json').write_text(json.dumps({'SHA256':digest,'实际编译Java':len(sources),'归档成员':len(content),'完整本体':False},ensure_ascii=False,indent=2),'utf8')
