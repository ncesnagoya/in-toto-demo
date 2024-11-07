#!/bin/bash

# テスト表No136
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataのmaterialsに不要なファイルdevil/src/update.cを挿入 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials src/update.c devil/src/update.c --products src/update.c --metadata-directory link_metadata -- bash src/updatescript.sh 

echo "code Link metadata書き換え完了"