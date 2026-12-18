#!/bin/bash
set -e

echo "Waiting for local MySQL..."

until mysql -h 127.0.0.1 -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SELECT 1" >/dev/null 2>&1
do
  sleep 5
done

echo "Local MySQL is ready."

echo "Waiting for MySQL Writer..."

until mysql -h mysql-write -ureplicator -p"$MYSQL_REPLICATION_PASSWORD" -e "SELECT 1" >/dev/null 2>&1
do
  sleep 5
done

echo "MySQL Writer is ready."

echo "Configuring replication..."

mysql -h 127.0.0.1 -uroot -p"$MYSQL_ROOT_PASSWORD" \
  -e "STOP REPLICA;" || true

mysql -h 127.0.0.1 -uroot -p"$MYSQL_ROOT_PASSWORD" <<SQL
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='mysql-write',
  SOURCE_PORT=3306,
  SOURCE_USER='replicator',
  SOURCE_PASSWORD='${MYSQL_REPLICATION_PASSWORD}',
  SOURCE_AUTO_POSITION=1;

START REPLICA;

SET GLOBAL read_only = ON;
SET GLOBAL super_read_only = ON;
SQL

echo "Replication configuration completed."

while true
do
  sleep 3600
done
