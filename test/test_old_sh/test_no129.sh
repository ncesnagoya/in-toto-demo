#!/bin/bash

# テスト表No129
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataのcommandを変更 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials src/update.c --products src/update.c --metadata-directory link_metadata -- sed -i s/World/devil/g src/update.c 

echo "code Link metadata書き換え完了"