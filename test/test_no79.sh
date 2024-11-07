#!/bin/bash

# テスト表No77
cd /home/vagrant/demo2/develop_repository

# devil/bin/update.outをbin/update.outにコピー
cp devil/bin/update.out bin/update.out

# buildのLink metadataを作成 
in-toto-run --step-name build --use-dsse --signing-key ../functionary_build/build --materials src/update.c oss_lib/version/version.o makefile --products bin/update.out --metadata-directory link_metadata -- make

echo "build Link metadata書き換え完了"