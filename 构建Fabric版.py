"""从原作者固定版本与本仓库的移植差异重建 Fabric 1.21.11 版本。"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

repo = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--jdk', type=Path, required=True, help='JDK 21 根目录')
parser.add_argument('--work', type=Path, default=repo/'build', help='单独的构建目录')
parser.add_argument('--offline', action='store_true', help='仅使用已下载并通过哈希验证的文件')
args = parser.parse_args()
folder = args.work.resolve()
folder.mkdir(exist_ok=True, parents=True)
bin_dir = args.jdk.resolve()/'bin'
env = dict(os.environ, PORT_JAVA=str(bin_dir), PYTHONUTF8='1')
subprocess.run([bin_dir/'javac','-version'], check=True)
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def child(root, relative):
    path = (root/relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError(relative)
    return path

for row in json.loads((repo/'构建工具/依赖锁.json').read_text('utf8')):
    target = child(folder, row['路径'])
    if target.is_file() and digest(target) == row['SHA256']:
        continue
    if args.offline:
        raise SystemExit('本地依赖缺失或校验失败：'+row['路径'])
    target.parent.mkdir(exist_ok=True, parents=True)
    tmp = target.with_name(target.name+'.part')
    subprocess.run(['curl','-fLsS','--retry','3','-o',tmp,row['来源']],check=True)
    if digest(tmp) != row['SHA256']:
        raise ValueError('下载校验失败：'+row['路径'])
    tmp.replace(target)

project=folder/'移植工作区/FID'
project.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(repo/'Fabric移植源码.zip') as archive:
    for name in archive.namelist():
        target=child(project,name)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(archive.read(name))
    if set(archive.namelist())!={p.relative_to(project).as_posix() for p in (project/'src').rglob('*') if p.is_file()}:
        raise ValueError('构建目录存在额外源码')
sdk = folder/'02_来源与构建'
for path in (repo/'构建工具').iterdir():
    if path.suffix in {'.java','.py'}:
        shutil.copyfile(path,sdk/path.name)
with zipfile.ZipFile(folder/'公开编译依赖.zip','w') as out:
    for path in sorted((folder/'外部模组').glob('*.jar')):
        out.write(path,'mods/'+path.name)
for script in ['映射目标编译类.py','Fabric访问拓宽.py','构建烟火烹饪模块.py']:
    subprocess.run([sys.executable,'-X','utf8',sdk/script],env=env,cwd=folder,check=True)
jar = next((folder/'产物').glob('fid_cooking_port-*-fabric.jar'))
expected = '8970e3e7bc245752acbd9b876abf6a4329ffbaa60fa0ceae3390bce0e1548fb3'
if digest(jar) != expected:
    raise ValueError('构建产物与已验证版本的 SHA-256 不同')
print('成品', jar, expected)
