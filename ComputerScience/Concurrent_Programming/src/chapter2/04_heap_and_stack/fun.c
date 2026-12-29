#include <stdlib.h>
void fun1() {
    int a = 10;
    int *b = fun2(a);
    free(b);
}

void* fun2(int a) {
    int *tmp = (int*) malloc(sizeof(int));
    *tmp = a * 20;
    return tmp;
}