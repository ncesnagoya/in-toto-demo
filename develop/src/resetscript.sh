#!/bin/bash

#処理実行前にシェルスクリプトが置かれているディレクトリに移動してから処理を始める
cd /home/vagrant/demo2/develop/src

# 変更するファイルをバックアップする
# cp update.c update.c.bak

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' update.c

# "2"を"1"に置換
sed -i 's/2/1/g' update.c

echo "Replacement complete. Check update.c for changes."
