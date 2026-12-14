import subprocess, pathlib, datetime, sys
root=pathlib.Path(__file__).resolve().parent
cmd=['docker','compose','--env-file',str(root/'.env'),'-f',str(root/'compose.yaml')]
if len(sys.argv)==1:
    dest=root.parent.parent/('adminpro14-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.dump')
    with dest.open('xb') as f:
        subprocess.run(cmd+['exec','-T','db','sh','-c','pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"'],stdout=f,check=True)
    print(dest)
elif len(sys.argv)==3 and sys.argv[1]=='restore-new':
    name='restore_'+datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    subprocess.run(cmd+['exec','-T','db','sh','-c','createdb -U "$POSTGRES_USER" '+name],check=True)
    with open(sys.argv[2],'rb') as f:
        subprocess.run(cmd+['exec','-T','db','sh','-c','pg_restore --exit-on-error --no-owner -U "$POSTGRES_USER" -d '+name],stdin=f,check=True)
    print('Restored into separate database:',name)
else: raise SystemExit('Usage: backup.py [restore-new FILE]')
