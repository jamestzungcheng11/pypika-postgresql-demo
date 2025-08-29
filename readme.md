DB_CONFIG = {
    "host":"localhost",
    "port":5432,
    "dbname":"meubanco",
    "user":"james",
    "password":"james123"
}

def get_conn():
    """Cria e retorna uma conexão psycopg2 (caller deve commitar/fechar)."""
    return psycopg2.connect(**DB_CONFIG)
DB_CONFIG  dicionario com as informacoes do banco (host,porta ,nome do banco ,usuarios ,senha)
get_conn->e a funcao que tenta criar a conexao com o postgresql

users=Table(users)
addresses=Table("addresses")
users=representa a tabela de banco que seria o usuarios 
addressses=representa a tabela do enderecos para o banco de dados 
def insert_user(conn, first_name, last_name, email):
    q = (
        Query.into(users)
        .columns("first_name", "last_name", "email")
        .insert(Parameter("%s"), Parameter("%s"), Parameter("%s"))
    )
    sql = str(q) + " RETURNING id"
    params = (first_name, last_name, email)

    with conn.cursor() as cur:
        cur.execute(sql, params)
        new_id = cur.fetchone()[0]
    conn.commit()
    return new_id
paremeter("%S)=placeholder usado pelo o psycopg, que tenta evitar o sqlinjection
returning id=retorna o id do usuarios
params=(first_name,last_name,email) valores que vao no placeholders
cur.execute=(sql,params) execute no execury
new_id=cur.fetchone ->pega o id que retorna no banco 
conn,=.commit()->confirmando a transacao 

def get_user_with_address(conn, user_id):
    q = (
        Query.from_(users)
        .join(addresses)
        .on(users.id == addresses.user_id)
        .select(
            users.id,
            users.first_name,
            users.last_name,
            users.email,
            addresses.city,
            addresses.state,
        )
        .where(users.id == Parameter("%s"))
    )
    sql = str(q)
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql, (user_id,))
        return cur.fetchone()
 esse trecho realiza o processos do join,entre o usuario e o adrreses 
 realdictcursor, retornam o dicionarios do python
 cur.fecthone(),pegando apenas o primeiro resultados (nome).
 def update_user_email(conn, user_id, new_email):
    q = Query.update(users).set(users.email, Parameter("%s")).where(users.id == Parameter("%s"))
    sql = str(q)
    params = (new_email, user_id)
    with conn.cursor() as cur:
        cur.execute(sql, params)
        affected = cur.rowcount
    conn.commit()
    return affected
 criam o update realizando o processos do pypika 

 atualiza o email usando user_id 
 cur.rowcount()=retornam os numeros afetadas 

 def delete_user(conn, user_id):
    q = Query.from_(users).delete().where(users.id == Parameter("%s"))
    sql = str(q)
    with conn.cursor() as cur:
        cur.execute(sql, (user_id,))
        affected = cur.rowcount
    conn.commit()
    return affected
//esse trecho realizam a exclusao do pypika 
deletam o usuario do id.

cur.rowcount → retorna quantas linhas foram deletadas.

if __name__ == "__main__":
    conn = get_conn()
    try:
        uid = insert_user(conn, "james", "Guo", "james@example.com")
        print("Insert id:", uid)

        user = get_user_with_address(conn, uid)
        print("User + address:", user)

        updated = update_user_email(conn, uid, "novo@email.com")
        print("Update rows:", updated)

        deleted = delete_user(conn, uid)
        print("Deleted rows:", deleted)

    finally:
        conn.close()

conecte ao banco de dados 
executa os metodos de insercao , consulta , atualizacao e delecao.
finally:conn.close(),garante a conexao seja fechado mesmo caso houver erro.
