#!/bin/bash

# テスト表No138
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataにはbin/update.outと書き込む 
in-toto-run --step-name package --use-dsse --signing-key ../functionary_package/package --materials devil/bin/update.out oss_lib/hello/libhello.so --products devil/bin/update.out --metadata-directory link_metadata -- tar -cvzf update.tar.gz bin/update.out oss_lib/hello/libhello.so

echo "build Link metadata書き換え完了"