(module
  (import "ux" "host_call4" (func $uxb_host_call4 (param i32 i32 i32 i32 i32) (result i32)))
  (import "ux" "print_f64" (func $ux_print_f64 (param f64)))
  (import "ux" "host_number4" (func $uxb_host_number4 (param i32 f64 f64 f64 f64) (result f64)))
  (memory $memory 20)
  (export "memory" (memory $memory))
  (global $uxb_mem_virtual_size (mut i32) (i32.const 1048576))
  (func $uxb_mem_check (param $mode i32) (param $addr i32) (param $len i64)
    (if (i32.ne (local.get $mode) (i32.const 2)) (then
      (if (i64.gt_u (i64.add (i64.extend_i32_u (local.get $addr)) (local.get $len)) (i64.extend_i32_u (global.get $uxb_mem_virtual_size))) (then
        (drop (call $uxb_host_call4 (i32.const 68) (local.get $addr) (i32.wrap_i64 (local.get $len)) (global.get $uxb_mem_virtual_size) (i32.const 0)))
        unreachable))))
  )
  (func $uxb_mem_virtual_init (param $total i32) (result i32)
    (memory.fill (i32.const 0) (i32.const 0) (i32.const 1048576))
    (global.set $uxb_mem_virtual_size (local.get $total))
    i32.const 1
  )
  (func $uxb_mem_load (param $mode i32) (param $addr i32) (param $width i32) (result i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $addr) (i64.extend_i32_u (local.get $width)))
    (if (result i32) (i32.eq (local.get $width) (i32.const 1))
      (then (i32.load8_u (local.get $addr)))
      (else (if (result i32) (i32.eq (local.get $width) (i32.const 2))
        (then (i32.load16_u (local.get $addr)))
        (else (if (result i32) (i32.eq (local.get $width) (i32.const 4))
          (then (i32.load (local.get $addr)))
          (else unreachable))))))
  )
  (func $uxb_mem_store (param $mode i32) (param $addr i32) (param $value i32) (param $width i32) (result i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $addr) (i64.extend_i32_u (local.get $width)))
    (if (i32.eq (local.get $width) (i32.const 1))
      (then (i32.store8 (local.get $addr) (local.get $value)))
      (else (if (i32.eq (local.get $width) (i32.const 2))
        (then (i32.store16 (local.get $addr) (local.get $value)))
        (else (if (i32.eq (local.get $width) (i32.const 4))
          (then (i32.store (local.get $addr) (local.get $value)))
          (else unreachable))))))
    i32.const 1
  )
  (func $uxb_mem_copy (param $mode i32) (param $src i32) (param $dst i32) (param $count i32) (param $width i32) (result i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $src) (i64.mul (i64.extend_i32_u (local.get $count)) (i64.extend_i32_u (local.get $width))))
    (call $uxb_mem_check (local.get $mode) (local.get $dst) (i64.mul (i64.extend_i32_u (local.get $count)) (i64.extend_i32_u (local.get $width))))
    (memory.copy (local.get $dst) (local.get $src) (i32.mul (local.get $count) (local.get $width)))
    i32.const 1
  )
  (func $uxb_mem_fill (param $mode i32) (param $dst i32) (param $value i32) (param $count i32) (param $width i32) (result i32)
    (local $i i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $dst) (i64.mul (i64.extend_i32_u (local.get $count)) (i64.extend_i32_u (local.get $width))))
    i32.const 0
    local.set $i
    block $done
      loop $fill
        (br_if $done (i32.ge_u (local.get $i) (local.get $count)))
        (if (i32.eq (local.get $width) (i32.const 1)) (then
          (i32.store8 (i32.add (local.get $dst) (local.get $i)) (local.get $value))
        ) (else (if (i32.eq (local.get $width) (i32.const 2)) (then
          (i32.store16 (i32.add (local.get $dst) (i32.mul (local.get $i) (i32.const 2))) (local.get $value))
        ) (else (if (i32.eq (local.get $width) (i32.const 4)) (then
          (i32.store (i32.add (local.get $dst) (i32.mul (local.get $i) (i32.const 4))) (local.get $value))
        ) (else unreachable))))))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        br $fill
      end
    end
    i32.const 1
  )
  (func $uxb_mem_load64 (param $mode i32) (param $addr i32) (result i64)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $addr) (i64.const 8))
    (i64.load (local.get $addr))
  )
  (func $uxb_mem_store64 (param $mode i32) (param $addr i32) (param $value i64) (result i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $addr) (i64.const 8))
    (i64.store (local.get $addr) (local.get $value))
    i32.const 1
  )
  (func $uxb_mem_fill64 (param $mode i32) (param $dst i32) (param $value i64) (param $count i32) (result i32)
    (local $i i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $dst) (i64.mul (i64.extend_i32_u (local.get $count)) (i64.const 8)))
    block $done
      loop $fill
        (br_if $done (i32.ge_u (local.get $i) (local.get $count)))
        (i64.store (i32.add (local.get $dst) (i32.mul (local.get $i) (i32.const 8))) (local.get $value))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        br $fill
      end
    end
    i32.const 1
  )
  (func $uxb_mem_read_sequence (param $mode i32) (param $addr i32) (param $length i32) (result i32)
    (local $h i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $addr) (i64.extend_i32_u (local.get $length)))
    (if (i32.eqz (local.get $length)) (then (return (i32.const 0))))
    (local.set $h (call $__uxb_str_alloc (local.get $length)))
    (memory.copy (i32.load (local.get $h)) (local.get $addr) (local.get $length))
    local.get $h
  )
  (func $uxb_mem_write_sequence (param $mode i32) (param $dst i32) (param $src i32) (param $length i32) (result i32)
    (local $n i32)
    (if (i32.eq (local.get $mode) (i32.const 2)) (then unreachable))
    (call $uxb_mem_check (local.get $mode) (local.get $dst) (i64.extend_i32_u (local.get $length)))
    (if (i32.eqz (local.get $src)) (then (return (i32.const 1))))
    (local.set $n (i32.load offset=4 (local.get $src)))
    (if (i32.lt_u (local.get $length) (local.get $n)) (then (local.set $n (local.get $length))))
    (memory.copy (local.get $dst) (i32.load (local.get $src)) (local.get $n))
    i32.const 1
  )
  ;; STRING is a pointer to {ptr, byte_len, capacity, flags}, all i32.
  ;; Zero is the canonical empty value. Immutable values may share descriptors.
  ;; Dynamic descriptors and bytes use a per-instance arena outside user memory.
  (global $__str_heap (mut i32) (i32.const 0))


  (func $__uxb_str_alloc (export "__uxb_str_alloc") (param $len i32) (result i32)
    (local $h i32) (local $end i32) (local $size i32) (local $pages i32)
    (if (i32.lt_s (local.get $len) (i32.const 0)) (then unreachable))
    (if (i32.gt_u (local.get $len) (i32.const 1073741800)) (then unreachable))
    (if (i32.eqz (global.get $__str_heap))
      (then (global.set $__str_heap (i32.shl (memory.size) (i32.const 16)))))
    (local.set $h (global.get $__str_heap))
    (local.set $end (i32.and (i32.add (local.get $h) (i32.add (local.get $len) (i32.const 23))) (i32.const -8)))
    (if (i32.lt_u (local.get $end) (local.get $h)) (then unreachable))
    (local.set $size (i32.shl (memory.size) (i32.const 16)))
    (if (i32.gt_u (local.get $end) (local.get $size)) (then
      (local.set $pages (i32.shr_u (i32.add (i32.sub (local.get $end) (local.get $size)) (i32.const 65535)) (i32.const 16)))
      (if (i32.eq (memory.grow (local.get $pages)) (i32.const -1)) (then unreachable))))
    (i32.store (local.get $h) (i32.add (local.get $h) (i32.const 16)))
    (i32.store offset=4 (local.get $h) (local.get $len))
    (i32.store offset=8 (local.get $h) (local.get $len))
    (i32.store offset=12 (local.get $h) (i32.const 2))
    (global.set $__str_heap (local.get $end))
    (local.get $h))






;; S-292: INSTR([start,] a, b) -> 1 tabanli ilk konum, yoksa 0. start<1 -> 1; bos b -> start (start<=len+1), degilse 0 (common/uxb_text_instr.fbs).


  (func $MAIN (result i64)
    (local $__pc i32)
    (local $__uidx i32)
    (local $__result i64)
    (local $__T1 i32)
    (local $__T2 f64)
    i32.const 0
    local.set $__pc
    block $exit
      loop $dispatch
        local.get $__pc
        i32.const 0
        i32.eq
        if
      ;; .\tests\kv_kapanis\s341_randomize_contract.uxb:3:11 LOAD_CONST lexeme=1
      i32.const 1
      local.set $__T1
      i32.const 5
      i32.const 1
      i32.const 0
      i32.const 0
      i32.const 0
      call $uxb_host_call4
      drop
      ;; .\tests\kv_kapanis\s341_randomize_contract.uxb:4:7 HOST_IMPORT lexeme=RND
      i32.const 4
      f64.const 0
      f64.const 0
      f64.const 0
      f64.const 0
      call $uxb_host_number4
      local.set $__T2
      ;; .\tests\kv_kapanis\s341_randomize_contract.uxb:4:7 HOST_IMPORT lexeme=RND
      local.get $__T2
      call $ux_print_f64
      i32.const 1000
      i32.const 0
      i32.const 0
      i32.const 0
      i32.const 0
      call $uxb_host_call4
      drop
      ;; .\tests\kv_kapanis\s341_randomize_contract.uxb:4:7 RET lexeme=RND
      i64.const 0
      local.set $__result
      br $exit
          br $exit
        end
        br $exit
      end
    end
    local.get $__result
  )
  (export "MAIN" (func $MAIN))
)
