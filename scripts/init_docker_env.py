from pathlib import Path
import secrets
p=Path(__file__).resolve().parents[1]/'deploy14/.env'
key=secrets.token_hex(48)
with p.open('x',encoding='utf-8') as f:
    f.write(f'ADMINPRO_BASE_SETTINGS=config.settings\nADMINPRO_PRODUCTION=0\nADMINPRO_SECRET_KEY={key}\nSECRET_KEY={key}\nPOSTGRES_DB=adminpro\nPOSTGRES_USER=adminpro\nPOSTGRES_PASSWORD={secrets.token_hex(24)}\n')
print('Docker environment created; keep it private.')
