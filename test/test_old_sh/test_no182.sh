#test用テスト表no1
# 9.27 結合テスト
# （参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
# テスト表No.1,
# test_create_layout182.py, devil/update.c
# current dir: /home/vagrant/demo2/develop_repository
cd /home/vagrant/demo2/develop_repository/devil

# # 変更するファイルをバックアップする
# cp update.c update.c.bak

# # "World"を"Japan"に置換
# sed -i 's/World/Japan/g' update.c

# # "1"を"2"に置換
# sed -i 's/1/2/g' update.c

# # develop_repository dirに移動
# cd ..

# devil/update.cをsrc/update.cにコピーする
cp src/update.c ../src/update.c

# devil_codeのLink metadataを作成
in-toto-run --step-name devil_code --use-dsse --signing-key ../../functionary_code/code --products src/update.c --metadata-directory ../link_metadata --no-command

echo "Replacement complete. Check update.c for changes."