struct Item layout(explicit) {
    value: u64 @ 0
    flags: u64 @ 8
}

static_assert sizeof(Item) == 16

extern fn malloc(size: usize)
    -> owned<void> @ rax
    abi(sysv64)
    fails(rax == 0)
    must_check

pub fn item_new(value: u64 @ rdi)
    -> owned<Item> @ rax
    abi(sysv64)
    frame(auto)
{
    local saved_value: u64

    mov [saved_value], value

    call malloc(sizeof(Item)) else .error
    reg item: owned<Item> = rax

    mov rcx, [saved_value]
    mov [item.value], rcx
    mov [item.flags], 0

    return
.error:
    zero rax
    return
}
