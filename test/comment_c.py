import sys


def comment_c(file_path):
    with open(file_path, "r") as f:
        lines = f.readlines()

    # 1,2行目のコメント状態を確認
    if lines[0].startswith("//") and lines[1].startswith("//"):
        # すでにコメントアウトされている -> コメントを外す
        lines[0] = lines[0][2:]  # `//` を削除
        lines[1] = lines[1][2:]
        print("コメントを外しました。")
    else:
        # コメントアウトされていない -> コメントアウトする
        lines[0] = "//" + lines[0]
        lines[1] = "//" + lines[1]
        print("コメントアウトしました。")

    # 更新した内容を書き戻す
    with open(file_path, "w") as f:
        f.writelines(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("使い方: python comment_c.py update.c")
        sys.exit(1)

    comment_c(sys.argv[1])