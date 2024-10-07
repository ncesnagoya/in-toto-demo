CC = gcc
CFLAGS = -Wall

TARGET = ./bin/update.out
SRCDIR = ./src
SRC = $(wildcard $(SRCDIR)/*.c) 
OBJDIR = ./obj
OBJ = $(addprefix $(OBJDIR)/, $(notdir $(SRC:.c=.o)))

all: $(TARGET)

# $@:ターゲットファイル、$^:ターゲットが依存するすべてのファイル
# -L:ライブラリのpath、-lhello:libhello.soのlibと.soを除いた形
# -Wl,-rpathは実行時に共有ライブラリの場所を指定する
$(TARGET): $(OBJ) ./oss_lib/version/version.o 
	$(CC) $(CFLAGS) -o $@ $^ -Loss_lib/hello -lhello -Wl,-rpath,./oss_lib/hello

$(OBJDIR)/%.o: $(SRCDIR)/%.c
	$(CC) $(CFLAGS) -c $(SRC) -o $(OBJ)

#補足
# $(wildcard $(SRCDIR)/*.c)：SRCDIRの全ての.cファイルを指定
# $(SOURCES:.cpp=.o)：各ソースファイルの拡張子を .cpp から .o に変更
# $(notdir $(SOURCES:.cpp=.o))：各オブジェクトファイルのパスからディレクトリ部分を取り除いたリスト
# $(addprefix $(OBJDIR)/, ...)：指定したディレクトリ（$(OBJDIR)）に対して、その後に続く各要素を追加