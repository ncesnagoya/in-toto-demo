#!/bin/bash

# テスト表No31
cd /home/vagrant/demo2/develop_repository

# codeのLink metadataを作成
# Link metadataにはbin/update.outと書き込む 
in-toto-run --step-name build --use-dsse --signing-key ../functionary_build/build --materials src/update.c oss_lib/version/version.o makefile --products devil/bin/update.out --lstrip-paths devil/ --metadata-directory link_metadata -- make 

echo "build Link metadata書き換え完了"