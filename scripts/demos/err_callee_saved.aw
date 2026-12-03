fn bad_restore(x: u64 @ rdi, y: u64 @ rsi) abi(sysv64) {
    push rbx
    push r12
    mov rbx, x
    mov r12, y
    pop rbx         // pops the slot that holds r12's value
    pop r12
    ret
}
