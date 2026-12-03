fn bad_stack_merge(x: u64 @ rdi) abi(sysv64) {
    push rbx
    test x, x
    jz .done        // enters .done with RSP delta = -8
    pop rbx         // enters .done with RSP delta = 0
.done:
    ret
}
