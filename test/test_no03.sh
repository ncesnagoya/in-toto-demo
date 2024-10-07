#!/bin/bash

# テスト表No3 artifacts一括修正スクリプト　未完成
arg=$1
case $arg in
    no3exe)
        cd /home/vagrant/demo2/develop_repository/devil/src
        # 変更するファイルをバックアップする
        cp update.c update.c.bak
        # "World"を"Japan"に置換
        sed -i 's/World/Japan/g' update.c
        # "1"を"2"に置換
        sed -i 's/1/2/g' update.c
        echo "Replacement complete. Check update.c for changes."
        # develop_repositoryのディレクトリへ移動
        cd /home/vagrant/demo2/develop_repository
        # devil_codeのLink metadataを作成
        in-toto-run --step-name devil_code --use-dsse --key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command
        ;;
    no3res)
        cd /home/vagrant/demo2/develop_repository/devil/src
        # "Japan"を"World"に置換
        sed -i 's/Japan/World/g' update.c
        # "2"を"1"に置換
        sed -i 's/2/1/g' update.c
        echo "Replacement complete. Check update.c for changes."
        # develop_repositoryのディレクトリへ移動
        cd /home/vagrant/demo2/develop_repository
        # devil_codeのLink metadataを作成
        in-toto-run --step-name devil_code --use-dsse --key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command

        
        cd /home/vagrant/demo2/develop_repository/devil/src
