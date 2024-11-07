#!/bin/bash

# テスト表No137
cd /home/vagrant/demo2/develop_repository

# buildのLink metadataを修正
# Link metadataのcommandを変更
in-toto-run --step-name build --use-dsse --signing-key ../functionary_build/build --materials src/update.c oss_lib/version/version.o makefile --products bin/update.out --metadata-directory link_metadata -- cp devil/bin/update.out bin/update.out

echo "build Link metadata書き換え完了"