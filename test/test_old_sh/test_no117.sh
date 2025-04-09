#!/bin/bash

# テスト表No117
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataのmaterialsであるsrc/update.c→devil/src/update.cと変更 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials devil/src/update.c --products src/update.c --metadata-directory link_metadata -- bash src/updatescript.sh 

echo "code Link metadata書き換え完了"