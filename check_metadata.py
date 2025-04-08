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

# # 1.Layout fileの内容を確認
# layout = Metadata.load("owner_ecu01/root.layout")
# print("layout: ", layout.get_payload())


# # 2.ex_code.776a00e2.linkの内容を確認
# ex_code = Metadata.load(
#     "develop_repository/link_metadata/ex_code.776a00e2.link")
# print("ex_code", ex_code.payload)

# # 3.code.210dcc50.linkの内容を確認
# code = Metadata.load("develop_repository/link_metadata/code.210dcc50.link")
# print("code", code.payload)

# # 4.build.be06db20.linkの内容を確認
# build = Metadata.load("develop_repository/link_metadata/build.be06db20.link")
# print("build", build.payload)
# # # print(build.signatures)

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
code = Metadata.load("develop_repository/link_metadata/create-code.210dcc50.link")
print("create-code", code.payload)

# 12.pack.e5619639.linkの内容を確認
code = Metadata.load("develop_repository/link_metadata/pack.e5619639.link")
print("pack", code.payload)

# 13 .simple.layoutの内容を確認
layout = Metadata.load("simple.layout")
print("layout: ", layout.get_payload())

# layout = Layout()
# layout.set_relative_expiration(days=10)
# metablock = Metablock(signed=layout)
# print("metablock", type(metablock), metablock)

# layout.get_step_by_name("code")
# print(layout)

# ディレクトリコピー、削除テスト
# copytree("develop_repository/link_metadata",
#  "develop_repository/final_product/link_metadata")
# copyfile("develop_repository/bin/update.out",
#  "develop_repository/final_product/update.out")
# dir_to_delete = "develop_repository/final_product/link_metadata"
# rmtree(dir_to_delete)
# os.remove("develop_repository/final_product/update.out")

# layout = layout.get_payload()
# print(layout.steps[0])
# # print(layout.keys.values())
# step_name = "code"
# name_list = list(step.name for step in layout.steps)
# print(name_list)
# # ['import', 'ex_code', 'makefile', 'code', 'build', 'package']
# layout_dict = {}
# for step in layout.steps:
#     layout_dict[step.name] = step
# print(layout_dict.get(step_name))
# index = name_list.index(step_name)
# step_data = layout.steps[index]
# print(step_data.pubkeys)
# print(list(layout.steps.index()))
# list = list(step for step in layout.steps if step.name == "code")
# print(type(list[0]))

# for step in layout.steps:
#     print("name", step.name)
#     if step.name == "code":
#         code_step = step
#         print("code_step", type(code_step))
#         materials = code_step.expected_materials
#         print("materials: ", materials, type(materials))


# # print(version.payload_type)
# # print(version.signatures[0].keyid)
# # print(len(version.signatures))
# # print(version.signatures[0].signature)

# makefile = Metadata.load(
#   "/home/vagrant/demo2/develop_repository/link_metadata/makefile.2f89b927.link")
# print("makefile", makefile.payload)
# # print(makefile.signatures[0].keyid)
