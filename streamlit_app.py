import os

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import streamlit as st

st.set_page_config(page_title="Gempa USGS", layout="wide")
st.title("Pemantauan gempa USGS")
db = os.getenv("PGDATABASE", "")
modes = {"gempa_usgs": "Live", "gempa_usgs_uji": "Replay / uji",
         "gempa_usgs_uji_live": "Live / uji koneksi"}
if db not in modes:
    st.error("Periksa PGDATABASE pada terminal dashboard.")
    st.stop()
mode_replay = db == "gempa_usgs" and st.sidebar.checkbox("Tampilkan replay sampel USGS")
label_mode = "Replay file GeoJSON" if mode_replay else modes[db]
st.caption(f"Mode {label_mode}  |  Database {db}  |  Waktu WIB")
st.button("Muat ulang")
threshold = st.number_input("Magnitudo lebih dari", value=4.0, step=0.1)


def frame(conn, sql, params=()):
    return pd.read_sql(text(sql), conn, params=dict(params))


def show(conn):
    status = frame(conn, """
        SELECT poll_id, status, started_at AT TIME ZONE 'Asia/Jakarta' AS mulai_wib,
               error_message FROM poll ORDER BY poll_id DESC LIMIT 1
    """)
    if status.empty:
        st.info("Belum ada polling. Jalankan kolektor lalu klik Muat ulang.")
        return
    last, stale = conn.execute(text("""
        SELECT max(received_at) AT TIME ZONE 'Asia/Jakarta',
               now() - max(received_at) > interval '2 minutes'
        FROM poll WHERE status='ok'
    """)).fetchone()
    st.subheader("Kondisi kolektor")
    st.dataframe(status, hide_index=True)
    st.write("Polling sukses terakhir (WIB)", str(last) if last else "Belum ada")
    if status.iloc[0]["status"] == "error":
        st.error("Percobaan terakhir gagal. Periksa pesan galat pada tabel.")
    if stale and label_mode.startswith("Live"):
        st.warning("Lebih dari dua menit sejak polling sukses terakhir.")

    st.subheader("Gempa terbaru di atas ambang")
    latest = frame(conn, """
        SELECT event_id, event_time AT TIME ZONE 'Asia/Jakarta' AS kejadian_wib,
               place, mag, depth_km FROM latest_quake WHERE mag > :ambang
        ORDER BY event_time DESC, event_id
    """, {"ambang": threshold})
    st.dataframe(latest, hide_index=True)

    st.subheader("Jumlah kejadian per jam dan kelas kedalaman")
    hourly = frame(conn, """
        SELECT date_trunc('hour', event_time AT TIME ZONE 'Asia/Jakarta') AS jam_wib,
               CASE WHEN depth_km < 70 THEN 'dangkal'
                    WHEN depth_km < 300 THEN 'menengah' ELSE 'dalam' END AS kelas,
               count(*) AS jumlah
        FROM latest_quake GROUP BY 1, 2 ORDER BY 1 DESC, 2
    """)
    st.caption("Semua magnitudo. Setiap ID dihitung sekali pada versi terbarunya.")
    st.dataframe(hourly, hide_index=True)
    if not hourly.empty:
        chart = hourly.pivot(index="jam_wib", columns="kelas", values="jumlah")
        st.bar_chart(chart.fillna(0).sort_index())

    st.subheader("Riwayat revisi")
    ids = frame(conn, "SELECT event_id FROM quake ORDER BY event_id")
    if not ids.empty:
        event = st.selectbox("ID gempa", ids["event_id"].tolist())
        history = frame(conn, """
            SELECT updated_at AT TIME ZONE 'Asia/Jakarta' AS revisi_wib, mag,
                   lag(mag) OVER (ORDER BY updated_at) AS mag_sebelumnya,
                   place, review_status FROM quake_version WHERE event_id=:event
            ORDER BY updated_at
        """, {"event": event})
        st.dataframe(history, hide_index=True)


@st.cache_resource
def db_engine():
    return create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)

try:
    with db_engine().connect().execution_options(isolation_level="REPEATABLE READ") as conn:
        if mode_replay:
            siap = conn.execute(text("SELECT to_regclass('uji_replay.latest_quake')")).scalar()
            if siap is None:
                st.info("Jalankan Uji 1 (replay) di notebook, lalu klik Muat ulang.")
                st.stop()
            conn.execute(text("SET LOCAL search_path TO uji_replay"))
        show(conn)
except SQLAlchemyError as exc:
    st.error(f"PostgreSQL: {exc}")
