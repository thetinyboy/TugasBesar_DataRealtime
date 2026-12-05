SELECT event_id, event_time, place, mag, depth_km
FROM latest_quake WHERE mag > 4.0
ORDER BY event_time DESC, event_id;

SELECT date_trunc('hour', event_time AT TIME ZONE 'Asia/Jakarta') AS jam_wib,
  CASE WHEN depth_km < 70 THEN 'dangkal'
       WHEN depth_km < 300 THEN 'menengah'
       ELSE 'dalam' END AS kelas, count(*) AS jumlah
FROM latest_quake GROUP BY 1, 2 ORDER BY 1 DESC, 2;

SELECT updated_at, mag,
  lag(mag) OVER (ORDER BY updated_at) AS mag_sebelumnya,
  place, review_status
FROM quake_version WHERE event_id = (SELECT event_id FROM quake_version
               GROUP BY event_id ORDER BY count(*) DESC, event_id LIMIT 1)
ORDER BY updated_at;
