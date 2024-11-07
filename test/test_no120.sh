#!/bin/bash

# テスト表No118
cd /home/vagrant/demo2/develop_repository

# packageのLink metadataを修正
# Link metadataのmaterialsであるbin/update.out→devil/bin/update.outと変更
in-toto-run --step-name package --use-dsse --signing-key ../functionary_package/package --materials devil/bin/update.out oss_lib/hello/libhello.so --products update.tar.gz --metadata-directory link_metadata -- tar -cvzf update.tar.gz bin/update.out oss_lib/hello/libhello.so

echo "package Link metadata書き換え完了"