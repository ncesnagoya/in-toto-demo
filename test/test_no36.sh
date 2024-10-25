#!/bin/bash

# テスト表No36
# cd /home/vagrant/demo2/functionary_code
# cp code.pub code.pub.bak
# cp mcode.pub code.pub

cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataにはsrc/update.cと書き込む 
in-toto-run --step-name code --use-dsse --key ../functionary_build/build --materials src/update.c --products devil/src/update.c --lstrip-paths devil/ --metadata-directory link_metadata -- bash src/updatescript.sh 
echo "code Link metadata書き換え完了"

# ↑で生成されるcode.2f89b927.linkをcode.776a00e2.linkにrename
cd link_metadata
mv code.2f89b927.link code.776a00e2.link
cd ..
echo rename完了
