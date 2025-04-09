#!/bin/bash

# テスト表No81
cd /home/vagrant/demo2/develop_repository

# devil/update.tar.gzをupdate.tar.gzにコピー
cp devil/devil_update.tar.gz update.tar.gz

# packageのLink metadataを作成 
in-toto-run --step-name package --use-dsse --signing-key ../functionary_package/package --materials bin/update.out oss_lib/hello/libhello.so --products update.tar.gz --metadata-directory link_metadata -- tar -cvzf update.tar.gz bin/update.out oss_lib/hello/libhello.so

echo "package Link metadata書き換え完了"
