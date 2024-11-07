#!/bin/bash

# テスト表No136
cd /home/vagrant/demo2/develop_repository

bash src/resetscript.sh
# codeのLink metadataを作成
# Link metadataのmaterialsにREQUIREで指定されたファイルを含めない
in-toto-run --step-name code --use-dsse --signing-key ../functionary_code/code --materials src/update.c --products src/update.c --metadata-directory link_metadata -- bash src/updatescript.sh 

echo "code Link metadata書き換え完了"