from .connection import get_redshift_connection

def get_table_count(schema, table_name):
    conn = get_redshift_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table_name}")
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0]

def get_all_views(schema="public"):
    conn = get_redshift_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name
        FROM svv_tables
        WHERE table_schema = %s AND table_type = 'VIEW'
    """, (schema,))
    views = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return views
