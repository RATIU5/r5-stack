package calc

// existing note
clamp_add :: proc(a, b, lo, hi: i64) -> i64 {
    return clamp(a + b, lo, hi)
}
