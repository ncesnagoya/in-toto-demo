#!/bin/bash

# テスト表No3

cd /home/vagrant/demo2/develop_repository/devil/src
# # 変更するファイルをバックアップする
# cp update.c update.c.bak

# "World"を"Japan"に置換
sed -i 's/World/Japan/g' update.c

# "1"を"2"に置換
sed -i 's/1/2/g' update.c

echo "Replacement complete. Check update.c for changes."

# develop_repositoryのディレクトリへ移動
cd /home/vagrant/demo2/develop_repository

# devil_codeのLink metadataを作成
in-toto-run --step-name devil_code --use-dsse --signing-key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command
