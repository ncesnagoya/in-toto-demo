#!/bin/bash

# テスト表No77
cd /home/vagrant/demo2/develop_repository

# devil/src/update.cをsrc/update.cにコピー
cp devil/src/update.c src/update.c

# codeのLink metadataを作成 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials src/update.c --products src/update.c --metadata-directory link_metadata -- bash src/updatescript.sh

echo "code Link metadata書き換え完了"