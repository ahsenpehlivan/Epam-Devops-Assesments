#!/bin/bash

set -euo pipefail

# a) Start from clean copy of passwd
cp passwd passwd_new

# b) Change shell for user saned from /usr/sbin/nologin to /bin/bash using AWK
awk -F: '
BEGIN { OFS=":" }
$1 == "saned" { $7 = "/bin/bash" }
{ print }
' passwd_new > passwd_new.tmp
mv passwd_new.tmp passwd_new

# c) Change shell for user avahi from /usr/sbin/nologin to /bin/bash using SED
sed '/^avahi:/ s#/usr/sbin/nologin#/bin/bash#' passwd_new > passwd_new.tmp
mv passwd_new.tmp passwd_new

# d) Keep only 1st, 3rd, 5th and 7th columns (colon-separated)
awk -F: '
BEGIN { OFS=":" }
{
    print $1, $3, $5, $7
}
' passwd_new > passwd_new.tmp
mv passwd_new.tmp passwd_new

# e) Remove all lines containing word "daemon"
sed '/daemon/d' passwd_new > passwd_new.tmp
mv passwd_new.tmp passwd_new

# f) Change shell for all users with even UID to /bin/zsh
#    After step (d), file format is: user:UID:GECOS:shell
awk -F: '
BEGIN { OFS=":" }
{
    uid = $2 + 0
    if (uid % 2 == 0) {
        $4 = "/bin/zsh"
    }
    print
}
' passwd_new > passwd_new.tmp
mv passwd_new.tmp passwd_new

# g) passwd_new should not have a new line at the end of the file
#    Remove final newline character
truncate -s -1 passwd_new
