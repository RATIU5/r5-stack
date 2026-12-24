package pair

Error :: enum {
    None,
    Too_Big,
}

make_pair :: proc(n: i32, allocator := context.allocator) -> (a, b: []i64, err: Error) {
    return
}
