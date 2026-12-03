extern fn ext_fn() abi(sysv64)

fn bad_clobber(x: u64 @ rdi) -> u64 @ rax abi(sysv64) frame(auto) {
    reg len: u64 = rcx
    mov len, x
    call ext_fn
    add len, 1      // rcx was clobbered by sysv64 call!
    mov rax, len
    return
}
