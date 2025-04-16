#include <stdio.h>
#include "../oss_lib/hello/hello.h"
#include "../oss_lib/version/version.h"

int main(){
    char *place = "World";
    hello(place);

    int num = 1;
    version(num);

    printf("devildevildevil");

    return 0;
}
