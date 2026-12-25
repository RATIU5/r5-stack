package par

Stats :: struct {
    sum:   u64,
    max:   u64,
    count: i64,
}

process :: proc(chunks: [][]u32, workers: i32) -> Stats {
    stats: Stats
    for chunk in chunks {
        squares := make([dynamic]u64)
        for v in chunk {
            append(&squares, u64(v) * u64(v))
        }
        for s in squares {
            stats.sum += s
            stats.max = max(stats.max, s)
            stats.count += 1
        }
        delete(squares)
    }
    return stats
}
