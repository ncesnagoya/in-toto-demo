#!/bin/bash

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' update.c

# "2"を"1"に置換
sed -i 's/2/1/g' update.c

echo "Replacement complete. Check update.c for changes."

# develop_repositoryのディレクトリへ移動
cd /home/vagrant/demo2/develop_repository
# devil_codeのLink metadataを作成
in-toto-run --step-name devil_code --use-dsse --key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command

# devil_packageのLink metadataを作成
in-toto-run --step-name devil_package --use-dsse --key ../../functionary_package/package --materials bin/update.out oss_lib/hello/libhello.so --products update.tar.gz --metadata-directory ../link_metadata -- tar -cvzf update.tar.gz bin/update.out oss_lib/hello/libhello.so

