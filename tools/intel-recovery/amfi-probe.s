.text
.globl _main
.p2align 4, 0x90
_main:
    movl $0x72415857, %edx
    xorl %eax, %eax
    retq
