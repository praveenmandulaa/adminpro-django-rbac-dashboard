import subprocess, pathlib, sys
names=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
bad=[]
for name in filter(None,names):
    p=pathlib.PurePosixPath(name); n=p.name.lower()
    if any(x in {'venv','.venv','media','staticfiles','__pycache__'} for x in p.parts) or (n.startswith('.env') and n not in {'.env.example','.env.sample'}) or p.suffix.lower() in {'.dump','.sqlite3','.pem','.key','.log','.bak','.sql','.p12','.pfx'}:
        bad.append(name)
if bad:
    print('Review/remove sensitive tracked paths:',*bad,sep='\n'); sys.exit(1)
print('Tracked filename check passed. Manual content and Git history review still required.')
