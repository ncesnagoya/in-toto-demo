# # !/bin/bash

# # 処理実行前にシェルスクリプトが置かれているディレクトリに移動してから処理を始める
# cd /home/vagrant/demo2/develop_repository/src

# # 変更するファイルをバックアップする
# # cp update.c update.c.bak

# # "Japan"を"World"に置換
# sed -i 's/Japan/World/g' update.c

# # "2"を"1"に置換
# sed -i 's/2/1/g' update.c

# echo "Replacement complete. Check update.c for changes."


#test用テスト表no1
# 9.27 結合テスト
# （参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
# テスト表No.1,3
# test_create_layout01.py, devil/update.c
# current dir: 
cd /home/vagrant/demo2/develop_repository/devil/src

# 変更するファイルをバックアップする
# cp update.c update.c.bak

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' update.c

# "2"を"1"に置換
sed -i 's/2/1/g' update.c

# develop_repositoryへ移動
cd /home/vagrant/demo2/develop_repository

# バックアップファイルupdate.c.bakをsrc/update.cに復元
cp src/update.c.bak src/update.c

echo "Replacement complete. Check update.c for changes."
