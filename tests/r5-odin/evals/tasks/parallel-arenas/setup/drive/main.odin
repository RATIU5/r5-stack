package main

import "core:fmt"
import "core:time"

import "../par"

CHUNK :: 500000
CHUNKS :: 32

#assert(CHUNK > 0)
#assert(CHUNKS > 0)

main :: proc() {
    data := make([]u32, CHUNK, context.allocator)
    for j in 0 ..< CHUNK {
        data[j] = u32(j % 65536)
    }
    chunks := make([][]u32, CHUNKS, context.allocator)
    for i in 0 ..< CHUNKS {
        chunks[i] = data
    }

    _ = par.process(chunks, 1)

    t0 := time.tick_now()
    one := par.process(chunks, 1)
    d1 := time.duration_milliseconds(time.tick_since(t0))
    t1 := time.tick_now()
    four := par.process(chunks, 4)
    d4 := time.duration_milliseconds(time.tick_since(t1))

    fmt.println("sum", four.sum)
    fmt.println("max", four.max)
    fmt.println("count", four.count)
    fmt.println("same_as_one_worker", one == four)
    fmt.println("speedup_x100", i64(100 * d1 / max(d4, 0.001)))
}
