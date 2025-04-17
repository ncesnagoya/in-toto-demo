"""
Layout file, Link metadataの内容を確認するためのスクリプト
確認方法
・No.が書かれたコメントアウトの下2行分をコメントアウトを外して
  demo2/ ディレクトリ配下で実行
  python3 check_metadata.py

"""

from in_toto.models.metadata import Metadata, Metablock
from in_toto.models.layout import Layout

# pattern = "src/update.c"
# print(list(pattern))
# print([pattern])

# 1.Layout fileの内容を確認
# layout = Metadata.load("owner_ecu01/root.layout")
# print("layout: ", layout.get_payload())


# 2.ex_code.776a00e2.linkの内容を確認
ex_code = Metadata.load(
    "develop_repository/link_metadata/ex_code.210dcc50.link")
print("ex_code", ex_code.payload)

# 3.code.210dcc50.linkの内容を確認
code = Metadata.load("develop_repository/link_metadata/code.210dcc50.link")
print("code", code.payload)

# 4.build.be06db20.linkの内容を確認
build = Metadata.load("develop_repository/link_metadata/build.be06db20.link")
print("build", build.payload)
# # print(build.signatures)

# # # 5.package.d2c05b6e.linkの内容を確認
# package = Metadata.load(
#     # "develop_repository/link_metadata/package.e5619639.link")
#     "final_product/package.e5619639.link")
# print("package", package.payload)

# 6.untar.linkの内容を確認
# untar = Metadata.load("develop_repository/final_product/untar.link")
# print(untar)

# 7.import.c4249e1f.linkの内容を確認
# importlink = Metadata.load(
#   "develop_repository/link_metadata/import.c4249e1f.link")
# print("import", importlink.payload)

# 8.devil_code.776a00e2.linkの内容を確認
# devil_code = Metadata.load(
#     "develop_repository/link_metadata/devil_code.776a00e2.link")
# print("devil_code", devil_code.payload)

# 9.devil_build.2f89b927.linkの内容を確認
# devil_build = Metadata.load(
#     "develop_repository/link_metadata/devil_build.2f89b927.link")
# print("devil_build", devil_build.payload)

# 10. devil_package.d2c05b6e.linkの内容を確認
# devil_package = Metadata.load(
#     "develop_repository/link_metadata/devil_package.d2c05b6e.link")
# print("devil_package", devil_package.payload)

# 11.create-code.210dcc50.linkの内容を確認
# code = Metadata.load(
#     "develop_repository/link_metadata/create-code.210dcc50.link")
# print("create-code", code.payload)

# # 12.pack.e5619639.linkの内容を確認
# pack = Metadata.load("develop_repository/link_metadata/pack.e5619639.link")
# print("pack", pack.payload)

# # 13 .simple.layoutの内容を確認
# simple = Metadata.load("simple.layout")
# print("layout: ", simple.get_payload())
