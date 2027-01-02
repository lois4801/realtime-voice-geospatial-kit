-- Reliability & SLA Audit Queries (realtime-voice-geospatial-kit)
SELECT sla_status, COUNT(*) AS requests, ROUND(AVG(latency_ms), 2) AS avg_latency_ms
FROM voice_dispatch_telemetry
GROUP BY sla_status
ORDER BY avg_latency_ms DESC;

SELECT call_session_id, MAX(latency_ms) AS peak_ms, MAX(retry_attempt) AS max_retries
FROM voice_dispatch_telemetry
GROUP BY call_session_id
ORDER BY peak_ms DESC;

SELECT circuit_state, COUNT(*) AS transitions
FROM voice_dispatch_telemetry
GROUP BY circuit_state;
