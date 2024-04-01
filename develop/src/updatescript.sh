#!/bin/bash

# 変更するファイルをバックアップする
cp update.c update.c.bak

# "World"を"Japan"に置換
sed -i 's/World/Japan/g' update.c

# "1"を"2"に置換
sed -i 's/1/2/g' update.c

echo "Replacement complete. Check update.c for changes."



