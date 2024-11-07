#!/bin/bash

# テスト表No131
cd /home/vagrant/demo2/develop_repository

# packageのLink metadataを作成
# Link metadataのcommandを変更
in-toto-run --step-name package --use-dsse --signing-key ../functionary_package/package --materials bin/update.out oss_lib/hello/libhello.so --products bin/update.out --metadata-directory link_metadata -- tar -cvzf update.tar.gz devil/bin/update.out oss_lib/hello/libhello.so

echo "Package Link metadata書き換え完了"