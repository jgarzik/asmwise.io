struct Res { x: u64 }
extern fn make_res() -> owned<Res> @ rax abi(sysv64)

fn leak() abi(sysv64) frame(auto) {
    call make_res()
    return          // owned<Res> in rax leaked on exit!
}
