#!/bin/bash

# テスト表No35
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataにはsrc/update.cと書き込む 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials src/update.c --products devil/src/update.c --lstrip-paths devil/ --metadata-directory link_metadata -- bash src/updatescript.sh 

echo "code Link metadata書き換え完了"