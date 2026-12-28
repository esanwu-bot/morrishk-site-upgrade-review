-- Layer 1 database infrastructure bootstrap
-- Derived from T1 reviewed design commit 5b67ffbcfa0dc32a5fa8600c769bcf2d371db086
-- Executed by controlled local DBA login postgres; NOT in a transaction because CREATE DATABASE is outside transaction blocks.
-- Passwords are intentionally NOT set here (out-of-band; no credentials committed to evidence/repo).

CREATE ROLE dsbit_admin_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE dsbit_admin_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE dsbit_admin_ro LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;

CREATE DATABASE dsbit_admin_local
  WITH OWNER = dsbit_admin_owner
       ENCODING = 'UTF8'
       LC_COLLATE = 'C'
       LC_CTYPE = 'C'
       TEMPLATE = template0;

GRANT CONNECT ON DATABASE dsbit_admin_local TO dsbit_admin_app, dsbit_admin_ro;