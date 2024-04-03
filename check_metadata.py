from in_toto.models.metadata import Metadata, Envelope

#write_code = Metadata.load("develop/link_metadata/write_code.885940df.link")
#print(write_code.payload)

#layout = Metadata.load("project_owner/root.layout")
#print(layout.payload)

#modify_code = Metadata.load("develop/link_metadata/modify_code.776a00e2.link")
#print(modify_code.payload)

#build = Metadata.load("develop/link_metadata/build.2f89b927.link")
#print(build.payload)

package = Metadata.load("develop/link_metadata/package.d2c05b6e.link")
print(package.payload)