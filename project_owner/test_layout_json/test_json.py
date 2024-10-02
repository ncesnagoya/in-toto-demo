import json

# 辞書型の変数
data = {
    "funcA": {
        "name": "key_funcA",
        "value": "test_key1"
    },
    "funcB": {
        "name": "key_funcB",
        "value": "test_key2"
    }
}

# JSONファイルに書き込み
with open('data.json', 'w') as json_file:
    json.dump(data, json_file, indent=4)


# "name" を新しい辞書のキーにして代入
def conv_key_value(json_data_key):
    key = {json_data_key['name']: {'keyid': json_data_key['value']}}
    return key


# JSONファイルを読み込み
with open('data.json', 'r') as json_file:
    data_loaded = json.load(json_file)

print("--------------------")
keys = []
for key, value in data_loaded.items():
    result = conv_key_value(value)
    keys.append(result)
    print(f"{key}: {result}")
print("--------------------")
for i in range(len(keys)):
    current_key = keys[i]
    dynamic_key = list(current_key.keys())[0]
    print(current_key[dynamic_key]['keyid'])
print("--------------------")
