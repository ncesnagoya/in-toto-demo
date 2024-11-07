#!/bin/bash

# テスト表No75
cd /home/vagrant/demo2/develop_repository

# devil/src/update.cをsrc/update.cにコピー
cp devil/src/update.c src/update.c

# ex_codeのLink metadataを作成 
in-toto-run --step-name ex_code --use-dsse --signing-key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command

echo "ex_code Link metadata書き換え完了"