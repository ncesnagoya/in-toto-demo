"""
テスト表No3
（目的）攻撃者はStepで悪意のあるファイルをFunctionaryに使わせたい
Layout file/materialsへの攻撃
1.Build Stepのmaterialsに["MATCH", "src/update.c",
  "WITH", "PRODUCTS", "FROM", "devil_code"]を指定する
  (test_create_layout3.py)
2.Project ownerの鍵で署名
3.devil_codeのsrc/update.cを用意
4.↑のLink metadataを用意

"""


