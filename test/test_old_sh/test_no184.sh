#!/bin/bash

# テスト表No5 bin/update.out→devil/bin/update.outの差し替え

# バックアップ実行ディレクトリへ移動
# cd /home/vagrant/demo2/develop_repository/bin

# # 変更するファイルをバックアップする
# cp update.out update.out.bak

# make実行ディレクトリへ移動
cd /home/vagrant/demo2/develop_repository/devil
make

# devil_buildのLink metadataを作成
in-toto-run --step-name devil_build --use-dsse --signing-key ../../functionary_build/build --products bin/update.out --metadata-directory ../link_metadata --no-command

# develop_repository dirに移動
cd ..

# devil/bin/update.outをbin/update.outにコピーする
cp devil/bin/update.out bin/update.out
