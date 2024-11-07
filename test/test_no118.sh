#!/bin/bash

# テスト表No118
cd /home/vagrant/demo2/develop_repository

# buildのLink metadataを修正
# Link metadataのmaterialsであるsrc/update.c→devil/src/update.cと変更
in-toto-run --step-name build --use-dsse --signing-key ../functionary_build/build --materials devil/src/update.c oss_lib/version/version.o makefile --products bin/update.out --metadata-directory link_metadata -- make 

echo "build Link metadata書き換え完了"