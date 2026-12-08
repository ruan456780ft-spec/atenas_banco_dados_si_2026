import argparse
from conexao import conectar

p = argparse.ArgumentParser(description='Consulta de clientes')
p.add_argument('--cidade', default=None)
p.add_argument('--limite', type=int, default=10)
p.add_argument('--pagina', type=int, default=1)
p.add_argument('--ordem', choices=['cid', 'nome', 'cidade'], default='cid')
a = p.parse_args()

if not 1 <= a.limite <= 100:
    p.error('O limite deve estar entre 1 e 100')

if a.pagina < 1:
    p.error('A pagina deve ser maior que zero')

offset = (a.pagina - 1) * a.limite
ordens = {'cid': 'cid', 'nome': 'nome, cid', 'cidade': 'cidade, cid'}

sql = 'SELECT cid,nome,cidade FROM CLIENTE'
params = []

if a.cidade is not None:
    sql += ' WHERE cidade=%s'
    params.append(a.cidade)

sql += ' ORDER BY ' + ordens[a.ordem]
sql += ' LIMIT %s OFFSET %s'
params.extend([a.limite, offset])

db = conectar()
try:
    with db.cursor() as c:
        c.execute(sql, tuple(params))
        for linha in c.fetchall():
            print(linha)
finally:
    db.close()
