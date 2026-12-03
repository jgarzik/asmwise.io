struct Res { x: u64 }
extern fn make_res() -> owned<Res> @ rax abi(sysv64)
extern fn free_res(r: consume<Res> @ rdi) abi(sysv64)

fn no_leak() abi(sysv64) frame(auto) {
    call make_res()
    call free_res(rax)
    return
}
