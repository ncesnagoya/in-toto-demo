from in_toto.models.metadata import Metadata, Metablock
from in_toto.models.layout import Layout

test = Metadata.load("develop/link_metadata/devil_code.776a00e2.link")
print("test", test.payload)

layout = Layout()
layout.set_relative_expiration(days=10)
metablock = Metablock(signed=layout)
print("metablock", type(metablock), metablock)

# layout.get_step_by_name("code")
# print(layout)


# ディレクトリコピー、削除テスト
# copytree("develop/link_metadata", "develop/final_product/link_metadata")
# copyfile("develop/bin/update.out", "develop/final_product/update.out")
# dir_to_delete = "develop/final_product/link_metadata"
# rmtree(dir_to_delete)
# os.remove("develop/final_product/update.out")


layout = Metadata.load("project_owner/root.layout")
print("layout: ", layout.get_payload())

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

# importlink = Metadata.load("develop/link_metadata/import.c4249e1f.link")
# print("import", importlink.payload)
# # print(version.payload_type)
# # print(version.signatures[0].keyid)
# # print(len(version.signatures))
# # print(version.signatures[0].signature)

# makefile = Metadata.load(
#   "/home/vagrant/demo2/develop/link_metadata/makefile.2f89b927.link")
# print("makefile", makefile.payload)
# # print(makefile.signatures[0].keyid)

ex_code = Metadata.load("develop/link_metadata/ex_code.776a00e2.link")
print("ex_code", ex_code.payload)

code = Metadata.load("develop/link_metadata/code.776a00e2.link")
print("code", code.payload)

# unfinished_code = Metadata.load(
#   "/home/vagrant/demo2/develop/.code.776a00e2.link-unfinished")
# print("unfinished_code: ", unfinished_code.payload)

# build = Metadata.load("develop/link_metadata/build.2f89b927.link")
# print("build", build.payload)
# # # # print(build.signatures)

# package = Metadata.load("develop/link_metadata/package.d2c05b6e.link")
# print("package", package.payload)

# untar = Metadata.load("develop/final_product/untar.link")
# print(untar)
