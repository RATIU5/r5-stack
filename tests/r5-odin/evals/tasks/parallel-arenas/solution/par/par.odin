package par

import vmem "core:mem/virtual"
import "core:thread"

Stats :: struct {
    sum:   u64,
    max:   u64,
    count: i64,
}

Job :: struct {
    chunks:  [][]u32,
    worker:  i32,
    workers: i32,
    result:  Stats,
}

run_job :: proc(t: ^thread.Thread) {
    job := cast(^Job)t.data
    assert(job.workers >= 1)
    arena: vmem.Arena
    if vmem.arena_init_growing(&arena) != nil {
        return
    }
    defer vmem.arena_destroy(&arena)
    allocator := vmem.arena_allocator(&arena)

    for i := job.worker; i < i32(len(job.chunks)); i += job.workers {
        squares := make([]u64, len(job.chunks[i]), allocator)
        for v, j in job.chunks[i] {
            squares[j] = u64(v) * u64(v)
        }
        for s in squares {
            job.result.sum += s
            job.result.max = max(job.result.max, s)
            job.result.count += 1
        }
        vmem.arena_free_all(&arena)
    }
}

process :: proc(chunks: [][]u32, workers: i32) -> Stats {
    n := max(workers, 1)
    assert(n >= 1)
    jobs := make([]Job, n, context.allocator)
    defer delete(jobs, context.allocator)
    threads := make([]^thread.Thread, n, context.allocator)
    defer delete(threads, context.allocator)

    for i in 0 ..< n {
        jobs[i] = Job {
            chunks  = chunks,
            worker  = i,
            workers = n,
        }
        threads[i] = thread.create(run_job)
        threads[i].data = &jobs[i]
        thread.start(threads[i])
    }

    stats: Stats
    for i in 0 ..< n {
        thread.join(threads[i])
        thread.destroy(threads[i])
        stats.sum += jobs[i].result.sum
        stats.max = max(stats.max, jobs[i].result.max)
        stats.count += jobs[i].result.count
    }
    return stats
}
