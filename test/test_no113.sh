#!/bin/bash

# テスト表No113
cd /home/vagrant/demo2/develop_repository

# packageのLink metadataを作成
# Link metadataにはbin/update.outと書き込む 
in-toto-run --step-name package --use-dsse --signing-key ../functionary_package/package --materials bin/update.out oss_lib/hello/libhello.so --products devil_update.tar.gz --lstrip-paths devil/ --metadata-directory link_metadata -- tar -cvzf devil_update.tar.gz bin/update.out oss_lib/hello/libhello.so

echo "package Link metadata書き換え完了"