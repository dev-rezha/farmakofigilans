import os
from contextlib import contextmanager

try:
    import psycopg2
    import psycopg2.extras
except Exception:
    psycopg2 = None

import pg8000


def _env(*keys, default=None):
    for key in keys:
        value = os.getenv(key)
        if value not in (None, ""):
            return value
    return default


DB_CONFIG = {
    "dbname": _env("DB_NAME", "POSTGRES_DB", "PGDATABASE", default="postgres"),
    "user": _env("DB_USER", "POSTGRES_USER", "PGUSER", default="postgres"),
    "password": _env("DB_PASSWORD", "POSTGRES_PASSWORD", "PGPASSWORD", default="Raffiandhik4"),
    "host": _env("DB_HOST", "POSTGRES_HOST", "PGHOST", default="localhost"),
    "port": _env("DB_PORT", "POSTGRES_PORT", "PGPORT", default="5432"),
}


@contextmanager
def get_conn():
    if psycopg2:
        conn = psycopg2.connect(**DB_CONFIG)
    else:
        conn = pg8000.connect(
            database=DB_CONFIG["dbname"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            host=DB_CONFIG["host"],
            port=int(DB_CONFIG["port"]),
        )
    try:
        yield conn
    finally:
        conn.close()


def _obat_filter_clause(obat: str):
    if not obat or obat.lower() == "all":
        return "", []
    return " WHERE obat_target = %s", [obat]


def get_karakteristik(obat: str = "all"):
    where_clause, params = _obat_filter_clause(obat)
    sql = f"""
        SELECT
            obat_target,
            COUNT(*) AS total_unggahan,
            COUNT(*) FILTER (
                WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
            ) AS total_laporan_eso,
            ROUND(
                (
                    COUNT(*) FILTER (
                        WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
                    )::numeric / NULLIF(COUNT(*)::numeric, 0)
                ) * 100,
                2
            ) AS persentase_eso
        FROM public.tweets_farmakovigilans
        {where_clause}
        GROUP BY obat_target
        ORDER BY obat_target
    """
    with get_conn() as conn:
        if psycopg2 and conn.__class__.__module__.startswith("psycopg2"):
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            return [dict(r) for r in rows]
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in rows]


def get_gejala_populer(obat: str = "all", top_n: int = 10):
    where_clause, params = _obat_filter_clause(obat)
    sql = f"""
        SELECT
            obat_target,
            UNNEST(gejala_terdeteksi) AS jenis_gejala,
            COUNT(*) AS frekuensi
        FROM public.tweets_farmakovigilans
        {where_clause}
        {"AND" if where_clause else "WHERE"} COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
        AND gejala_terdeteksi IS NOT NULL
        GROUP BY obat_target, UNNEST(gejala_terdeteksi)
        ORDER BY frekuensi DESC
        LIMIT %s
    """
    params = [*params, top_n]
    with get_conn() as conn:
        if psycopg2 and conn.__class__.__module__.startswith("psycopg2"):
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            return [dict(r) for r in rows]
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in rows]


def get_kinerja_sistem(obat: str = "all"):
    where_clause, params = _obat_filter_clause(obat)
    sql = f"""
        WITH metrics AS (
            SELECT
                obat_target,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
                    AND label_sistem = 'ESO'
                )::numeric AS tp,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'Non-ESO'
                    AND label_sistem = 'Non-ESO'
                )::numeric AS tn,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'Non-ESO'
                    AND label_sistem = 'ESO'
                )::numeric AS fp,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
                    AND label_sistem = 'Non-ESO'
                )::numeric AS fn
            FROM public.tweets_farmakovigilans
            {where_clause}
            GROUP BY obat_target
        )
        SELECT
            obat_target,
            ROUND((tp + tn) / NULLIF(tp + tn + fp + fn, 0), 4) AS accuracy,
            ROUND(tp / NULLIF(tp + fp, 0), 4) AS precision,
            ROUND(tp / NULLIF(tp + fn, 0), 4) AS sensitivity,
            ROUND(
                (2 * (tp / NULLIF(tp + fp, 0)) * (tp / NULLIF(tp + fn, 0))) /
                NULLIF((tp / NULLIF(tp + fp, 0)) + (tp / NULLIF(tp + fn, 0)), 0),
                4
            ) AS f1_score
        FROM metrics
        ORDER BY obat_target
    """
    with get_conn() as conn:
        if psycopg2 and conn.__class__.__module__.startswith("psycopg2"):
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            return [dict(r) for r in rows]
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in rows]


def get_evaluasi_model(obat: str = "all"):
    where_clause, params = _obat_filter_clause(obat)
    sql = f"""
        WITH metrics AS (
            SELECT
                obat_target,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
                    AND label_sistem = 'ESO'
                )::numeric AS tp,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'Non-ESO'
                    AND label_sistem = 'Non-ESO'
                )::numeric AS tn,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'Non-ESO'
                    AND label_sistem = 'ESO'
                )::numeric AS fp,
                COUNT(*) FILTER (
                    WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
                    AND label_sistem = 'Non-ESO'
                )::numeric AS fn
            FROM public.tweets_farmakovigilans
            {where_clause}
            GROUP BY obat_target
        )
        SELECT
            obat_target,
            tp,
            tn,
            fp,
            fn,
            (tp + tn + fp + fn) AS total,
            ROUND((tp + tn) / NULLIF(tp + tn + fp + fn, 0), 4) AS accuracy,
            ROUND(tp / NULLIF(tp + fp, 0), 4) AS precision,
            ROUND(tp / NULLIF(tp + fn, 0), 4) AS sensitivity,
            ROUND(
                (2 * (tp / NULLIF(tp + fp, 0)) * (tp / NULLIF(tp + fn, 0))) /
                NULLIF((tp / NULLIF(tp + fp, 0)) + (tp / NULLIF(tp + fn, 0)), 0),
                4
            ) AS f1_score
        FROM metrics
        ORDER BY obat_target
    """
    with get_conn() as conn:
        if psycopg2 and conn.__class__.__module__.startswith("psycopg2"):
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            return [dict(r) for r in rows]
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in rows]


def get_tren_postingan_bulanan(obat: str = "all"):
    where_clause, params = _obat_filter_clause(obat)
    sql = f"""
        SELECT
            TO_CHAR(DATE_TRUNC('month', created_at), 'YYYY-MM') AS bulan,
            COUNT(*) AS total_postingan,
            COUNT(*) FILTER (
                WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'ESO'
            ) AS total_eso,
            COUNT(*) FILTER (
                WHERE COALESCE(NULLIF(label_manual, ''), label_sistem) = 'Non-ESO'
            ) AS total_non_eso
        FROM public.tweets_farmakovigilans
        {where_clause}
        GROUP BY DATE_TRUNC('month', created_at)
        ORDER BY DATE_TRUNC('month', created_at)
    """
    with get_conn() as conn:
        if psycopg2 and conn.__class__.__module__.startswith("psycopg2"):
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            return [dict(r) for r in rows]
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in rows]
