#!/bin/bash

# テスト表No36
# cd /home/vagrant/demo2/functionary_code
# cp code.pub code.pub.bak
# cp mcode.pub code.pub

cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataにはsrc/update.cと書き込む 
in-toto-run --step-name code --use-dsse --signing-key ../functionary_build/build --materials src/update.c --products devil/src/update.c --lstrip-paths devil/ --metadata-directory link_metadata -- bash src/updatescript.sh 
echo "code Link metadata書き換え完了"

# ↑で生成されるcode.2f89b927.linkをcode.776a00e2.linkにrename
# 2024.11.6 in-toto v3.0.0に伴う変更
# code.be06db20.link を code.210dcc50.link にrename
cd link_metadata
mv code.be06db20.link code.210dcc50.link
cd ..
echo rename完了
