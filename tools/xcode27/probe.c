#include <stdio.h>

int answer(void) {
    return 27 * 2;
}

int main(void) {
    int value = answer();
    printf("Xcode 27.2 Intel test: %d\n", value);
    return value == 54 ? 0 : 1;
}
