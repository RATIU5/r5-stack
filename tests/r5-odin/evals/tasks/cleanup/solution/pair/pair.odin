package pair

Error :: enum {
    None,
    Too_Big,
}

make_pair :: proc(n: i32, allocator := context.allocator) -> (a, b: []i64, err: Error) {
    if n > 8 {
        err = .Too_Big
        return
    }
    a = make([]i64, n, allocator)
    b = make([]i64, n * 2, allocator)
    return
}
