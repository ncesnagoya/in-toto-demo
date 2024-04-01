#in-toto/Dockerfiles/samples/complete_sample.py

from in_toto.models.layout import Layout, Step
from in_toto.models.metadata import Metablock
from securesystemslib import interface

# generate root key (project owner key)
interface.generate_and_write_rsa_keypair("root_key")
root_key = interface.import_rsa_privatekey_from_file("root_key")

# Generate two functionary keys
#interface.generate_and_write_rsa_keypair("build_key")
#interface.generate_and_write_rsa_keypair("analyze_key")
#build_key = interface.import_rsa_publickey_from_file("build_key.pub")
#analyze_key = interface.import_rsa_publickey_from_file("analyze_key.pub")