#!/bin/bash

# テスト表No07
cd /home/vagrant/demo2/develop_repository/devil/src

# artifactsを差し替え
cp updatec.bak update.c
# # ex_codeのLink metadataを作成
# in-toto-run --step-name devil_code --use-dsse --key ../../functionary_code/code --products src/update.c --metadata-directory ../link_metadata --no-command
