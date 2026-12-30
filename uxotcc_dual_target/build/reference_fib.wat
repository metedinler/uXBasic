(module
  (func $fib (param $n i32) (result i32)
    local.get $n
    i32.const 1
    i32.le_s
    if
      local.get $n
      return
    end
    local.get $n
    i32.const 1
    i32.sub
    call $fib
    local.get $n
    i32.const 2
    i32.sub
    call $fib
    i32.add
    return
    i32.const 0
  )
  (func $main (export "main") (result i32)
    i32.const 10
    call $fib
    return
    i32.const 0
  )
)
