
#!/bin/bash
set -e

ORDINAL="${HOSTNAME##*-}"
SERVER_ID=$((ORDINAL + 2))

cat > /tmp/replica.cnf <<EOF
[mysqld]
server-id=${SERVER_ID}
log_bin=mysql-bin
binlog_format=ROW
gtid_mode=ON
enforce_gtid_consistency=ON
EOF

exec /usr/local/bin/docker-entrypoint.sh mysqld \
  --defaults-extra-file=/tmp/replica.cnf
