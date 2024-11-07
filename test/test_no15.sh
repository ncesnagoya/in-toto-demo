#!/bin/bash

# テスト表No15
cd /home/vagrant/demo2/develop_repository

# ex_codeのLink metadataを作成 (productsのハッシュをdevil/src/update.cに)
# Link metadataにはdevil/src/update.cと書き込む 
in-toto-run --step-name ex_code --use-dsse --signing-key ../functionary_code/code --products devil/src/update.c --metadata-directory link_metadata --no-command

echo "ex_code Link metadata書き換え完了"