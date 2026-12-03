extern fn ext_fn() abi(sysv64)

fn safe_clobber(x: u64 @ rdi) -> u64 @ rax abi(sysv64) frame(auto) {
    save rbx, r12   // rbx is callee-saved; r12 keeps calls 16-byte aligned
    reg len: u64 = rbx
    mov len, x
    call ext_fn
    add len, 1
    mov rax, len
    restore rbx, r12
    return
}
