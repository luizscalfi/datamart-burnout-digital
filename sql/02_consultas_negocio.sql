-- Consultas analíticas sobre o Data Mart (SQL ANSI)

-- Necessidade 1: vulnerabilidade geracional
-- Risco médio de burnout, doomscrolling e qualidade do sono por faixa etária
SELECT
    d.faixa_etaria AS "Faixa Etária",
    ROUND(AVG(f.doomscrolling_duration), 2) AS "Média Doomscrolling (Hrs)",
    ROUND(AVG(f.burnout_risk), 2) AS "Risco de Burnout Médio (%)",
    ROUND(AVG(f.sleep_quality), 2) AS "Qualidade Média do Sono"
FROM Fato_Metricas_Digitais f
INNER JOIN Dim_Usuario d ON f.sk_usuario = d.sk_usuario
GROUP BY d.faixa_etaria
ORDER BY "Risco de Burnout Médio (%)" DESC;

-- Necessidade 2: perfil de uso do dispositivo e exaustão emocional
SELECT
    d.device_usage_type AS "Perfil de Uso do Dispositivo",
    COUNT(f.id_fato) AS "Volume de Usuários",
    ROUND(AVG(f.emotional_exhaustion), 2) AS "Exaustão Emocional Média"
FROM Fato_Metricas_Digitais f
INNER JOIN Dim_Usuario d ON f.sk_usuario = d.sk_usuario
GROUP BY d.device_usage_type
ORDER BY "Exaustão Emocional Média" DESC;
