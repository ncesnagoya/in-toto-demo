#!/bin/bash

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' update.c

# "2"を"1"に置換
sed -i 's/2/1/g' update.c

echo "Replacement complete. Check update.c for changes."

# developのディレクトリへ移動
cd /home/vagrant/demo2/develop
# devil_codeのLink metadataを作成
in-toto-run --step-name devil_code --use-dsse --key ../functionaryA/funcA --products src/update.c --metadata-directory link_metadata --no-command
