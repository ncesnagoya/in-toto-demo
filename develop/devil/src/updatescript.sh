#!/bin/bash
# テスト表_20240927.xlsx no.3用スクリプト
# 変更するファイルをバックアップする
cp update.c update.c.bak

# "World"を"Japan"に置換
sed -i 's/World/Japan/g' update.c

# "1"を"2"に置換
sed -i 's/1/2/g' update.c

echo "Replacement complete. Check update.c for changes."

# developのディレクトリへ移動
cd /home/vagrant/demo2/develop
# devil_codeのLink metadataを作成
in-toto-run --step-name devil_code --use-dsse --key ../functionaryA/funcA --products src/update.c --metadata-directory link_metadata --no-command

