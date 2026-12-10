-- Esquema estrela do Data Mart de burnout digital (Oracle)
-- Modelo lógico: docs/esquema_estrela.png

CREATE TABLE Dim_Usuario (
    sk_usuario        NUMBER(10)    PRIMARY KEY,
    faixa_etaria      VARCHAR2(10),
    device_usage_type VARCHAR2(50)
);

CREATE TABLE Dim_Ocupacao (
    sk_ocupacao       NUMBER(10)    PRIMARY KEY,
    occupation        VARCHAR2(100),
    work_mode         VARCHAR2(50),
    workspace_quality NUMBER(3)
);

CREATE TABLE Dim_Saude_Mental (
    sk_saude_mental       NUMBER(10)   PRIMARY KEY,
    mental_state          VARCHAR2(50),
    productivity_category VARCHAR2(50)
);

-- Granularidade: um registro por indivíduo
CREATE TABLE Fato_Metricas_Digitais (
    id_fato                NUMBER(10)   PRIMARY KEY,
    sk_usuario             NUMBER(10)   REFERENCES Dim_Usuario (sk_usuario),
    sk_ocupacao            NUMBER(10)   REFERENCES Dim_Ocupacao (sk_ocupacao),
    sk_saude_mental        NUMBER(10)   REFERENCES Dim_Saude_Mental (sk_saude_mental),
    user_id                VARCHAR2(50),
    social_media_hours     NUMBER(6,2),
    doomscrolling_duration NUMBER(6,2),
    stress_level           NUMBER(5,2),
    sleep_quality          NUMBER(5,2),
    emotional_exhaustion   NUMBER(5,2),
    burnout_risk           NUMBER(5,2)
);
