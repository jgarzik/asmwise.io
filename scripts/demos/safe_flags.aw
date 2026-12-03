fn safe_flags(a: u64 @ rdi, b: u64 @ rsi) -> u64 @ rax abi(sysv64) {
    cmp a, b -> f
    lea a, [a + 1]  // LEA leaves RFLAGS untouched
    je f, .eq
    zero rax
    ret
.eq:
    mov rax, 1
    ret
}
