import os
from pypika import Query, Table, Parameter
import psycopg2
from psycopg2.extras import RealDictCursor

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

# tabelas
users = Table("users")
addresses = Table("addresses")

def insert_user(conn, first_name, last_name, email):
    """Insere usuário usando placeholders (%s via Parameter) e retorna o id."""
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

def get_user_with_address(conn, user_id):
    """Busca user + endereço (exemplo com JOIN). Retorna None ou dict."""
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

def update_user_email(conn, user_id, new_email):
    """Atualiza email. Retorna número de linhas afetadas."""
    q = Query.update(users).set(users.email, Parameter("%s")).where(users.id == Parameter("%s"))
    sql = str(q)
    params = (new_email, user_id)
    with conn.cursor() as cur:
        cur.execute(sql, params)
        affected = cur.rowcount
    conn.commit()
    return affected

def delete_user(conn, user_id):
    q = Query.from_(users).delete().where(users.id == Parameter("%s"))
    sql = str(q)
    with conn.cursor() as cur:
        cur.execute(sql, (user_id,))
        affected = cur.rowcount
    conn.commit()
    return affected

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
