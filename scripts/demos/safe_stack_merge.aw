fn safe_stack_merge(x: u64 @ rdi) abi(sysv64) {
    push rbx
    test x, x
    jz .done
    add rbx, x
.done:
    pop rbx         // both paths restore rbx before ret
    ret
}
