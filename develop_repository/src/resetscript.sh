# # !/bin/bash

# code.pubを復元
cd /home/vagrant/demo2/functionary_code
cp code.pub.bak code.pub

# 処理実行前にシェルスクリプトが置かれているディレクトリに移動してから処理を始める
cd /home/vagrant/demo2/develop_repository/src

# 変更するファイルをバックアップする
# cp update.c update.c.bak

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' update.c

# "2"を"1"に置換
sed -i 's/2/1/g' update.c

# バックアップファイルから復元(demo2/develop_repository)
cd ..
cp src/update.c.bak src/update.c

# バックアップファイルから復元(demo2/develop_repository/devil)
cd devil
cp src/update.c.bak src/update.c

# ex_codeのLink metadataを作成 (productsのハッシュをsrc/update.cに)
# 2024.11.06 in-totov3.0.0に合わせてin-toto-runの引数--signing-key変更
cd ..
in-toto-run --step-name ex_code --use-dsse --signing-key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command
echo "Create ex_code Link metadata"

echo "Replacement complete. Check update.c for changes."


# #test用テスト表no1
# # 9.27 結合テスト
# # （参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
# # テスト表No.1,3
# # test_create_layout182.py, devil/update.c
# # current dir: 
# cd /home/vagrant/demo2/develop_repository/devil/src

# # 変更するファイルをバックアップする
# # cp update.c update.c.bak

# # "Japan"を"World"に置換
# sed -i 's/Japan/World/g' update.c

# # "2"を"1"に置換
# sed -i 's/2/1/g' update.c

# # develop_repositoryへ移動
# cd /home/vagrant/demo2/develop_repository

# # バックアップファイルupdate.c.bakをsrc/update.cに復元
# cp src/update.c.bak src/update.c

# echo "Replacement complete. Check update.c for changes."
