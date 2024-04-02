from in_toto.models.metadata import Metadata, Envelope

#metadata = Metadata.load("develop/link_metadata/write_code.885940df.link")
#print(metadata.payload)

layout = Metadata.load("project_owner/root.layout")
print(layout.payload)