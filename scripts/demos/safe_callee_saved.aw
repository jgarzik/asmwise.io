fn good_restore(x: u64 @ rdi, y: u64 @ rsi) abi(sysv64) {
    push rbx
    push r12
    mov rbx, x
    mov r12, y
    pop r12         // last pushed, first popped
    pop rbx
    ret
}
