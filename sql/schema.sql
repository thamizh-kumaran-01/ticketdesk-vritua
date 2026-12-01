-- Reference schema for PostgreSQL (also used later on Amazon RDS).
-- The app creates these tables automatically at startup; this file documents them
-- and lets you create them by hand: psql -h <host> -U <user> -d ticketdesk -f sql/schema.sql
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS tickets (
    id             SERIAL PRIMARY KEY,
    title          VARCHAR(200) NOT NULL,
    description    TEXT         NOT NULL DEFAULT '',
    priority       VARCHAR(20)  NOT NULL DEFAULT 'Medium',
    status         VARCHAR(20)  NOT NULL DEFAULT 'Open',
    created_by     INTEGER      NOT NULL REFERENCES users(id),
    attachment_key VARCHAR(500),
    created_at     TIMESTAMPTZ  DEFAULT now(),
    updated_at     TIMESTAMPTZ  DEFAULT now()
);
