#include <stdio.h>
#include "../oss_lib/hello/hello.h"
#include "../oss_lib/version/version.h"

int main(){
    char *place = "Japan";
    hello(place);

    int num = 2;
    version(num);

    printf("ダミー");

    return 0;
}
