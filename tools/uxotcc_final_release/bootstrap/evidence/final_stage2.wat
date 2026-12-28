(module
  (import "uxp" "uxp_init" (func $uxp_init (result i32)))
  (import "uxp" "uxp_source_len" (func $uxp_source_len (result i32)))
  (import "uxp" "uxp_source_byte" (func $uxp_source_byte (param i32) (result i32)))
  (import "uxp" "uxp_putc" (func $uxp_putc (param i32) (param i32) (result i32)))
  (import "uxp" "uxp_puti" (func $uxp_puti (param i32) (param i32) (result i32)))
  (import "uxp" "uxp_putfrag" (func $uxp_putfrag (param i32) (param i32) (result i32)))
  (import "uxp" "uxp_finish" (func $uxp_finish (param i32) (result i32)))
  (import "uxp" "uxp_report" (func $uxp_report (param i32) (param i32) (param i32) (result i32)))
  (import "uxp" "parse_expression" (func $parse_expression (result i32)))
  (import "uxp" "parse_statement" (func $parse_statement (result i32)))
  (memory (export "memory") 16)
  (func $fail (param $code i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 537496
    i32.load
    i32.const 0
    i32.eq
    if
      i32.const 1
      local.set $__tmp
      i32.const 537496
      local.get $__idx
      i32.store
      local.get $code
      i32.const 28
      i32.load
      i32.const 32
      i32.load
      call $uxp_report
      drop
    end
    i32.const 1
    i32.const -1
    i32.mul
    return
    i32.const 0
  )
  (func $char_at (param $position i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $position
    i32.const 0
    i32.lt_s
    if
      i32.const 0
      return
    end
    local.get $position
    i32.const 0
    i32.load
    i32.ge_s
    if
      i32.const 0
      return
    end
    local.get $position
    call $uxp_source_byte
    return
    i32.const 0
  )
  (func $current_char (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 4
    i32.load
    call $char_at
    return
    i32.const 0
  )
  (func $next_char (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 4
    i32.load
    i32.const 1
    i32.add
    call $char_at
    return
    i32.const 0
  )
  (func $advance_char (result i32)
    (local $value i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $value
    call $current_char
    local.set $value
    local.get $value
    i32.const 0
    i32.eq
    if
      i32.const 0
      return
    end
    i32.const 4
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 4
    local.get $__idx
    i32.store
    local.get $value
    i32.const 10
    i32.eq
    if
      i32.const 8
      i32.load
      i32.const 1
      i32.add
      local.set $__tmp
      i32.const 8
      local.get $__idx
      i32.store
      i32.const 1
      local.set $__tmp
      i32.const 12
      local.get $__idx
      i32.store
    else
      i32.const 12
      i32.load
      i32.const 1
      i32.add
      local.set $__tmp
      i32.const 12
      local.get $__idx
      i32.store
    end
    local.get $value
    return
    i32.const 0
  )
  (func $is_digit (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $value
    i32.const 48
    i32.lt_s
    if
      i32.const 0
      return
    end
    local.get $value
    i32.const 57
    i32.gt_s
    if
      i32.const 0
      return
    end
    i32.const 1
    return
    i32.const 0
  )
  (func $is_alpha (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $value
    i32.const 97
    i32.ge_s
    if
      local.get $value
      i32.const 122
      i32.le_s
      if
        i32.const 1
        return
      end
    end
    local.get $value
    i32.const 65
    i32.ge_s
    if
      local.get $value
      i32.const 90
      i32.le_s
      if
        i32.const 1
        return
      end
    end
    local.get $value
    i32.const 95
    i32.eq
    if
      i32.const 1
      return
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $name_char (param $name i32) (param $index i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $name
    i32.const 4
    i32.mul
    i32.const 262224
    i32.add
    i32.load
    local.get $index
    i32.add
    i32.const 4
    i32.mul
    i32.const 80
    i32.add
    i32.load
    return
    i32.const 0
  )
  (func $same_source_name (param $name i32) (param $start i32) (param $length i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    local.get $name
    i32.const 4
    i32.mul
    i32.const 266320
    i32.add
    i32.load
    local.get $length
    i32.ne
    if
      i32.const 0
      return
    end
    i32.const 0
    local.set $index
    block $break14
      loop $loop14
        local.get $index
        local.get $length
        i32.lt_s
        i32.eqz
        br_if $break14
        local.get $name
        local.get $index
        call $name_char
        local.get $start
        local.get $index
        i32.add
        call $char_at
        i32.ne
        if
          i32.const 0
          return
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop14
      end
    end
    i32.const 1
    return
    i32.const 0
  )
  (func $intern_range (param $start i32) (param $length i32) (result i32)
    (local $index i32)
    (local $data_index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $data_index
    local.get $length
    i32.const 0
    i32.le_s
    if
      i32.const 9001
      call $fail
      return
    end
    local.get $length
    i32.const 64
    i32.ge_s
    if
      i32.const 9002
      call $fail
      return
    end
    i32.const 1
    local.set $index
    block $break18
      loop $loop18
        local.get $index
        i32.const 270416
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break18
        local.get $index
        local.get $start
        local.get $length
        call $same_source_name
        i32.const 0
        i32.ne
        if
          local.get $index
          return
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop18
      end
    end
    i32.const 270416
    i32.load
    i32.const 1024
    i32.ge_s
    if
      i32.const 9003
      call $fail
      return
    end
    i32.const 270420
    i32.load
    local.get $length
    i32.add
    i32.const 65536
    i32.ge_s
    if
      i32.const 9004
      call $fail
      return
    end
    i32.const 270416
    i32.load
    i32.const 270420
    i32.load
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 262224
    i32.add
    local.get $__idx
    i32.store
    i32.const 270416
    i32.load
    local.get $length
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 266320
    i32.add
    local.get $__idx
    i32.store
    i32.const 0
    local.set $data_index
    block $break22
      loop $loop22
        local.get $data_index
        local.get $length
        i32.lt_s
        i32.eqz
        br_if $break22
        i32.const 270420
        i32.load
        local.get $start
        local.get $data_index
        i32.add
        call $char_at
        local.set $__tmp
        local.set $__idx
        local.get $__tmp
        i32.const 4
        i32.mul
        i32.const 80
        i32.add
        local.get $__idx
        i32.store
        i32.const 270420
        i32.load
        i32.const 1
        i32.add
        local.set $__tmp
        i32.const 270420
        local.get $__idx
        i32.store
        local.get $data_index
        i32.const 1
        i32.add
        local.set $data_index
        br $loop22
      end
    end
    i32.const 270416
    i32.load
    local.set $index
    i32.const 270416
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 270416
    local.get $__idx
    i32.store
    local.get $index
    return
    i32.const 0
  )
  (func $keyword_kind (param $name i32) (result i32)
    (local $length i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $length
    local.get $name
    i32.const 4
    i32.mul
    i32.const 266320
    i32.add
    i32.load
    local.set $length
    local.get $length
    i32.const 3
    i32.eq
    if
      local.get $name
      i32.const 0
      call $name_char
      i32.const 105
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 110
        i32.eq
        if
          local.get $name
          i32.const 2
          call $name_char
          i32.const 116
          i32.eq
          if
            i32.const 258
            return
          end
        end
      end
    end
    local.get $length
    i32.const 6
    i32.eq
    if
      local.get $name
      i32.const 0
      call $name_char
      i32.const 114
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 101
        i32.eq
        if
          local.get $name
          i32.const 2
          call $name_char
          i32.const 116
          i32.eq
          if
            local.get $name
            i32.const 3
            call $name_char
            i32.const 117
            i32.eq
            if
              local.get $name
              i32.const 4
              call $name_char
              i32.const 114
              i32.eq
              if
                local.get $name
                i32.const 5
                call $name_char
                i32.const 110
                i32.eq
                if
                  i32.const 259
                  return
                end
              end
            end
          end
        end
      end
    end
    local.get $length
    i32.const 2
    i32.eq
    if
      local.get $name
      i32.const 0
      call $name_char
      i32.const 105
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 102
        i32.eq
        if
          i32.const 260
          return
        end
      end
    end
    local.get $length
    i32.const 4
    i32.eq
    if
      local.get $name
      i32.const 0
      call $name_char
      i32.const 101
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 108
        i32.eq
        if
          local.get $name
          i32.const 2
          call $name_char
          i32.const 115
          i32.eq
          if
            local.get $name
            i32.const 3
            call $name_char
            i32.const 101
            i32.eq
            if
              i32.const 261
              return
            end
          end
        end
      end
    end
    local.get $length
    i32.const 5
    i32.eq
    if
      local.get $name
      i32.const 0
      call $name_char
      i32.const 119
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 104
        i32.eq
        if
          local.get $name
          i32.const 2
          call $name_char
          i32.const 105
          i32.eq
          if
            local.get $name
            i32.const 3
            call $name_char
            i32.const 108
            i32.eq
            if
              local.get $name
              i32.const 4
              call $name_char
              i32.const 101
              i32.eq
              if
                i32.const 262
                return
              end
            end
          end
        end
      end
      local.get $name
      i32.const 0
      call $name_char
      i32.const 98
      i32.eq
      if
        local.get $name
        i32.const 1
        call $name_char
        i32.const 114
        i32.eq
        if
          local.get $name
          i32.const 2
          call $name_char
          i32.const 101
          i32.eq
          if
            local.get $name
            i32.const 3
            call $name_char
            i32.const 97
            i32.eq
            if
              local.get $name
              i32.const 4
              call $name_char
              i32.const 107
              i32.eq
              if
                i32.const 263
                return
              end
            end
          end
        end
      end
    end
    i32.const 256
    return
    i32.const 0
  )
  (func $skip_space_comments (result i32)
    (local $value i32)
    (local $spacing i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $value
    i32.const 0
    local.set $spacing
    block $break53
      loop $loop53
        i32.const 1
        i32.eqz
        br_if $break53
        i32.const 1
        local.set $spacing
        block $break54
          loop $loop54
            local.get $spacing
            i32.const 0
            i32.ne
            i32.eqz
            br_if $break54
            i32.const 0
            local.set $spacing
            call $current_char
            local.set $value
            local.get $value
            i32.const 32
            i32.eq
            if
              call $advance_char
              drop
              i32.const 1
              local.set $spacing
            else
              local.get $value
              i32.const 9
              i32.eq
              if
                call $advance_char
                drop
                i32.const 1
                local.set $spacing
              else
                local.get $value
                i32.const 13
                i32.eq
                if
                  call $advance_char
                  drop
                  i32.const 1
                  local.set $spacing
                else
                  local.get $value
                  i32.const 10
                  i32.eq
                  if
                    call $advance_char
                    drop
                    i32.const 1
                    local.set $spacing
                  end
                end
              end
            end
            br $loop54
          end
        end
        call $current_char
        i32.const 47
        i32.eq
        if
          call $next_char
          i32.const 47
          i32.eq
          if
            block $break61
              loop $loop61
                call $current_char
                i32.const 0
                i32.ne
                i32.eqz
                br_if $break61
                call $current_char
                i32.const 10
                i32.eq
                if
                  br $break61
                end
                call $advance_char
                drop
                br $loop61
              end
            end
          else
            call $next_char
            i32.const 42
            i32.eq
            if
              call $advance_char
              drop
              call $advance_char
              drop
              block $break64
                loop $loop64
                  call $current_char
                  i32.const 0
                  i32.ne
                  i32.eqz
                  br_if $break64
                  call $current_char
                  i32.const 42
                  i32.eq
                  if
                    call $next_char
                    i32.const 47
                    i32.eq
                    if
                      br $break64
                    end
                  end
                  call $advance_char
                  drop
                  br $loop64
                end
              end
              call $current_char
              i32.const 0
              i32.eq
              if
                i32.const 9005
                call $fail
                return
              end
              call $advance_char
              drop
              call $advance_char
              drop
            else
              i32.const 0
              return
            end
          end
        else
          i32.const 0
          return
        end
        br $loop53
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $lex_raw (result i32)
    (local $value i32)
    (local $start i32)
    (local $name i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $value
    i32.const 0
    local.set $start
    i32.const 0
    local.set $name
    i32.const 8
    i32.load
    local.set $__tmp
    i32.const 72
    local.get $__idx
    i32.store
    i32.const 12
    i32.load
    local.set $__tmp
    i32.const 76
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 64
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 68
    local.get $__idx
    i32.store
    call $skip_space_comments
    drop
    i32.const 8
    i32.load
    local.set $__tmp
    i32.const 72
    local.get $__idx
    i32.store
    i32.const 12
    i32.load
    local.set $__tmp
    i32.const 76
    local.get $__idx
    i32.store
    call $current_char
    local.set $value
    local.get $value
    i32.const 0
    i32.eq
    if
      i32.const 0
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      i32.const 0
      return
    end
    local.get $value
    call $is_alpha
    i32.const 0
    i32.ne
    if
      i32.const 4
      i32.load
      local.set $start
      block $break70
        loop $loop70
          call $current_char
          call $is_alpha
          i32.const 0
          i32.ne
          i32.eqz
          br_if $break70
          call $advance_char
          drop
          br $loop70
        end
      end
      block $break71
        loop $loop71
          call $current_char
          call $is_digit
          i32.const 0
          i32.ne
          i32.eqz
          br_if $break71
          call $advance_char
          drop
          block $break72
            loop $loop72
              call $current_char
              call $is_alpha
              i32.const 0
              i32.ne
              i32.eqz
              br_if $break72
              call $advance_char
              drop
              br $loop72
            end
          end
          br $loop71
        end
      end
      local.get $start
      i32.const 4
      i32.load
      local.get $start
      i32.sub
      call $intern_range
      local.set $name
      local.get $name
      local.set $__tmp
      i32.const 68
      local.get $__idx
      i32.store
      local.get $name
      call $keyword_kind
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      i32.const 60
      i32.load
      return
    end
    local.get $value
    call $is_digit
    i32.const 0
    i32.ne
    if
      i32.const 0
      local.set $__tmp
      i32.const 64
      local.get $__idx
      i32.store
      block $break74
        loop $loop74
          call $current_char
          call $is_digit
          i32.const 0
          i32.ne
          i32.eqz
          br_if $break74
          i32.const 64
          i32.load
          i32.const 10
          i32.mul
          call $current_char
          i32.add
          i32.const 48
          i32.sub
          local.set $__tmp
          i32.const 64
          local.get $__idx
          i32.store
          call $advance_char
          drop
          br $loop74
        end
      end
      i32.const 257
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      i32.const 60
      i32.load
      return
    end
    local.get $value
    i32.const 61
    i32.eq
    if
      call $next_char
      i32.const 61
      i32.eq
      if
        call $advance_char
        drop
        call $advance_char
        drop
        i32.const 264
        local.set $__tmp
        i32.const 60
        local.get $__idx
        i32.store
        i32.const 60
        i32.load
        return
      end
    end
    local.get $value
    i32.const 33
    i32.eq
    if
      call $next_char
      i32.const 61
      i32.eq
      if
        call $advance_char
        drop
        call $advance_char
        drop
        i32.const 265
        local.set $__tmp
        i32.const 60
        local.get $__idx
        i32.store
        i32.const 60
        i32.load
        return
      end
    end
    local.get $value
    i32.const 60
    i32.eq
    if
      call $next_char
      i32.const 61
      i32.eq
      if
        call $advance_char
        drop
        call $advance_char
        drop
        i32.const 266
        local.set $__tmp
        i32.const 60
        local.get $__idx
        i32.store
        i32.const 60
        i32.load
        return
      end
    end
    local.get $value
    i32.const 62
    i32.eq
    if
      call $next_char
      i32.const 61
      i32.eq
      if
        call $advance_char
        drop
        call $advance_char
        drop
        i32.const 267
        local.set $__tmp
        i32.const 60
        local.get $__idx
        i32.store
        i32.const 60
        i32.load
        return
      end
    end
    local.get $value
    i32.const 43
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 45
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 42
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 47
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 37
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 40
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 41
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 123
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 125
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 91
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 93
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 59
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 44
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 61
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 60
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 62
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    local.get $value
    i32.const 33
    i32.eq
    if
      call $advance_char
      drop
      local.get $value
      local.set $__tmp
      i32.const 60
      local.get $__idx
      i32.store
      local.get $value
      return
    end
    call $advance_char
    drop
    i32.const 9006
    call $fail
    return
    i32.const 0
  )
  (func $copy_raw_current (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 60
    i32.load
    local.set $__tmp
    i32.const 16
    local.get $__idx
    i32.store
    i32.const 64
    i32.load
    local.set $__tmp
    i32.const 20
    local.get $__idx
    i32.store
    i32.const 68
    i32.load
    local.set $__tmp
    i32.const 24
    local.get $__idx
    i32.store
    i32.const 72
    i32.load
    local.set $__tmp
    i32.const 28
    local.get $__idx
    i32.store
    i32.const 76
    i32.load
    local.set $__tmp
    i32.const 32
    local.get $__idx
    i32.store
    i32.const 16
    i32.load
    return
    i32.const 0
  )
  (func $advance_token (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 36
    i32.load
    i32.const 0
    i32.ne
    if
      i32.const 40
      i32.load
      local.set $__tmp
      i32.const 16
      local.get $__idx
      i32.store
      i32.const 44
      i32.load
      local.set $__tmp
      i32.const 20
      local.get $__idx
      i32.store
      i32.const 48
      i32.load
      local.set $__tmp
      i32.const 24
      local.get $__idx
      i32.store
      i32.const 52
      i32.load
      local.set $__tmp
      i32.const 28
      local.get $__idx
      i32.store
      i32.const 56
      i32.load
      local.set $__tmp
      i32.const 32
      local.get $__idx
      i32.store
      i32.const 0
      local.set $__tmp
      i32.const 36
      local.get $__idx
      i32.store
      i32.const 16
      i32.load
      return
    end
    call $lex_raw
    drop
    call $copy_raw_current
    return
    i32.const 0
  )
  (func $peek_token (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 36
    i32.load
    i32.const 0
    i32.eq
    if
      call $lex_raw
      drop
      i32.const 60
      i32.load
      local.set $__tmp
      i32.const 40
      local.get $__idx
      i32.store
      i32.const 64
      i32.load
      local.set $__tmp
      i32.const 44
      local.get $__idx
      i32.store
      i32.const 68
      i32.load
      local.set $__tmp
      i32.const 48
      local.get $__idx
      i32.store
      i32.const 72
      i32.load
      local.set $__tmp
      i32.const 52
      local.get $__idx
      i32.store
      i32.const 76
      i32.load
      local.set $__tmp
      i32.const 56
      local.get $__idx
      i32.store
      i32.const 1
      local.set $__tmp
      i32.const 36
      local.get $__idx
      i32.store
    end
    i32.const 40
    i32.load
    return
    i32.const 0
  )
  (func $expect (param $kind i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 16
    i32.load
    local.get $kind
    i32.ne
    if
      i32.const 9100
      local.get $kind
      i32.add
      call $fail
      return
    end
    call $advance_token
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $is_main_name (param $name i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $name
    i32.const 4
    i32.mul
    i32.const 266320
    i32.add
    i32.load
    i32.const 4
    i32.ne
    if
      i32.const 0
      return
    end
    local.get $name
    i32.const 0
    call $name_char
    i32.const 109
    i32.ne
    if
      i32.const 0
      return
    end
    local.get $name
    i32.const 1
    call $name_char
    i32.const 97
    i32.ne
    if
      i32.const 0
      return
    end
    local.get $name
    i32.const 2
    call $name_char
    i32.const 105
    i32.ne
    if
      i32.const 0
      return
    end
    local.get $name
    i32.const 3
    call $name_char
    i32.const 110
    i32.ne
    if
      i32.const 0
      return
    end
    i32.const 1
    return
    i32.const 0
  )
  (func $find_global (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $index
    block $break108
      loop $loop108
        local.get $index
        i32.const 536680
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break108
        local.get $index
        i32.const 4
        i32.mul
        i32.const 533608
        i32.add
        i32.load
        local.get $name
        i32.eq
        if
          local.get $index
          return
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop108
      end
    end
    i32.const 1
    i32.const -1
    i32.mul
    return
    i32.const 0
  )
  (func $add_global (param $name i32) (param $size i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 537500
    i32.load
    i32.const 0
    i32.ne
    if
      i32.const 9201
      call $fail
      return
    end
    local.get $size
    i32.const 0
    i32.le_s
    if
      i32.const 9202
      call $fail
      return
    end
    local.get $name
    call $find_global
    i32.const 0
    i32.ge_s
    if
      i32.const 9203
      call $fail
      return
    end
    i32.const 536680
    i32.load
    i32.const 256
    i32.ge_s
    if
      i32.const 9204
      call $fail
      return
    end
    i32.const 536680
    i32.load
    local.set $index
    local.get $index
    local.get $name
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 533608
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    local.get $size
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 534632
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    i32.const 536684
    i32.load
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 535656
    i32.add
    local.get $__idx
    i32.store
    i32.const 536684
    i32.load
    local.get $size
    i32.const 4
    i32.mul
    i32.add
    local.set $__tmp
    i32.const 536684
    local.get $__idx
    i32.store
    i32.const 536680
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 536680
    local.get $__idx
    i32.store
    local.get $index
    return
    i32.const 0
  )
  (func $find_extern (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $index
    block $break114
      loop $loop114
        local.get $index
        i32.const 537200
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break114
        local.get $index
        i32.const 4
        i32.mul
        i32.const 536688
        i32.add
        i32.load
        local.get $name
        i32.eq
        if
          local.get $index
          return
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop114
      end
    end
    i32.const 1
    i32.const -1
    i32.mul
    return
    i32.const 0
  )
  (func $add_extern (param $name i32) (param $arity i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 537500
    i32.load
    i32.const 0
    i32.ne
    if
      i32.const 9210
      call $fail
      return
    end
    local.get $name
    call $find_extern
    local.set $index
    local.get $index
    i32.const 0
    i32.ge_s
    if
      local.get $index
      i32.const 4
      i32.mul
      i32.const 536944
      i32.add
      i32.load
      local.get $arity
      i32.ne
      if
        i32.const 9211
        call $fail
        return
      end
      local.get $index
      return
    end
    i32.const 537200
    i32.load
    i32.const 64
    i32.ge_s
    if
      i32.const 9212
      call $fail
      return
    end
    i32.const 537200
    i32.load
    local.set $index
    local.get $index
    local.get $name
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 536688
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    local.get $arity
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 536944
    i32.add
    local.get $__idx
    i32.store
    i32.const 537200
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 537200
    local.get $__idx
    i32.store
    local.get $index
    return
    i32.const 0
  )
  (func $find_local (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $index
    block $break120
      loop $loop120
        local.get $index
        i32.const 533596
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break120
        local.get $index
        i32.const 4
        i32.mul
        i32.const 532572
        i32.add
        i32.load
        local.get $name
        i32.eq
        if
          local.get $index
          return
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop120
      end
    end
    i32.const 1
    i32.const -1
    i32.mul
    return
    i32.const 0
  )
  (func $add_local (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    local.get $name
    call $find_local
    i32.const 0
    i32.ge_s
    if
      i32.const 9220
      call $fail
      return
    end
    i32.const 533596
    i32.load
    i32.const 256
    i32.ge_s
    if
      i32.const 9221
      call $fail
      return
    end
    i32.const 533596
    i32.load
    local.set $index
    local.get $index
    local.get $name
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 532572
    i32.add
    local.get $__idx
    i32.store
    i32.const 533596
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 533596
    local.get $__idx
    i32.store
    local.get $index
    return
    i32.const 0
  )
  (func $emit_mir (param $op i32) (param $a i32) (param $b i32) (param $text i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 532568
    i32.load
    i32.const 16384
    i32.ge_s
    if
      i32.const 9230
      call $fail
      return
    end
    i32.const 532568
    i32.load
    local.set $index
    local.get $index
    local.get $op
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 270424
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    local.get $a
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 335960
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    local.get $b
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 401496
    i32.add
    local.get $__idx
    i32.store
    local.get $index
    local.get $text
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 467032
    i32.add
    local.get $__idx
    i32.store
    i32.const 532568
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 532568
    local.get $__idx
    i32.store
    local.get $index
    return
    i32.const 0
  )
  (func $patch_mir_b (param $index i32) (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $index
    i32.const 0
    i32.lt_s
    if
      i32.const 9231
      call $fail
      return
    end
    local.get $index
    i32.const 532568
    i32.load
    i32.ge_s
    if
      i32.const 9232
      call $fail
      return
    end
    local.get $index
    local.get $value
    local.set $__tmp
    local.set $__idx
    local.get $__tmp
    i32.const 4
    i32.mul
    i32.const 401496
    i32.add
    local.get $__idx
    i32.store
    local.get $value
    return
    i32.const 0
  )
  (func $new_control (result i32)
    (local $result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $result
    i32.const 537484
    i32.load
    local.set $result
    i32.const 537484
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 537484
    local.get $__idx
    i32.store
    local.get $result
    return
    i32.const 0
  )
  (func $output_char (param $target i32) (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $target
    local.get $value
    call $uxp_putc
    return
    i32.const 0
  )
  (func $output_fragment (param $target i32) (param $fragment i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $target
    local.get $fragment
    call $uxp_putfrag
    return
    i32.const 0
  )
  (func $output_integer (param $target i32) (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $target
    local.get $value
    call $uxp_puti
    return
    i32.const 0
  )
  (func $output_name (param $target i32) (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $index
    block $break127
      loop $loop127
        local.get $index
        local.get $name
        i32.const 4
        i32.mul
        i32.const 266320
        i32.add
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break127
        local.get $target
        local.get $name
        local.get $index
        call $name_char
        call $output_char
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop127
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $output_newline (param $target i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $target
    i32.const 10
    call $output_char
    return
    i32.const 0
  )
  (func $output_indent (param $target i32) (param $count i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $index
    block $break128
      loop $loop128
        local.get $index
        local.get $count
        i32.lt_s
        i32.eqz
        br_if $break128
        local.get $target
        i32.const 32
        call $output_char
        drop
        local.get $target
        i32.const 32
        call $output_char
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop128
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $line_fragment (param $target i32) (param $fragment i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $target
    local.get $fragment
    call $output_fragment
    drop
    local.get $target
    call $output_newline
    return
    i32.const 0
  )
  (func $put_condition (param $target i32) (param $op i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $op
    i32.const 11
    i32.eq
    if
      local.get $target
      i32.const 101
      call $output_char
      drop
      i32.const 0
      return
    end
    local.get $op
    i32.const 12
    i32.eq
    if
      local.get $target
      i32.const 110
      call $output_char
      drop
      local.get $target
      i32.const 101
      call $output_char
      drop
      i32.const 0
      return
    end
    local.get $op
    i32.const 13
    i32.eq
    if
      local.get $target
      i32.const 108
      call $output_char
      drop
      i32.const 0
      return
    end
    local.get $op
    i32.const 14
    i32.eq
    if
      local.get $target
      i32.const 108
      call $output_char
      drop
      local.get $target
      i32.const 101
      call $output_char
      drop
      i32.const 0
      return
    end
    local.get $op
    i32.const 15
    i32.eq
    if
      local.get $target
      i32.const 103
      call $output_char
      drop
      i32.const 0
      return
    end
    local.get $target
    i32.const 103
    call $output_char
    drop
    local.get $target
    i32.const 101
    call $output_char
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $begin_outputs (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 537500
    i32.load
    i32.const 0
    i32.ne
    if
      i32.const 0
      return
    end
    i32.const 1
    local.set $__tmp
    i32.const 537500
    local.get $__idx
    i32.store
    i32.const 1
    i32.const 1
    call $line_fragment
    drop
    i32.const 1
    i32.const 2
    call $line_fragment
    drop
    i32.const 0
    local.set $index
    block $break135
      loop $loop135
        local.get $index
        i32.const 537200
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break135
        i32.const 1
        i32.const 3
        call $output_fragment
        drop
        i32.const 1
        local.get $index
        i32.const 4
        i32.mul
        i32.const 536688
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 1
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop135
      end
    end
    i32.const 1
    i32.const 4
    call $line_fragment
    drop
    i32.const 0
    local.set $index
    block $break136
      loop $loop136
        local.get $index
        i32.const 536680
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break136
        i32.const 1
        local.get $index
        i32.const 4
        i32.mul
        i32.const 533608
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 1
        i32.const 5
        call $output_fragment
        drop
        i32.const 1
        local.get $index
        i32.const 4
        i32.mul
        i32.const 534632
        i32.add
        i32.load
        call $output_integer
        drop
        i32.const 1
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop136
      end
    end
    i32.const 1
    i32.const 6
    call $line_fragment
    drop
    i32.const 2
    i32.const 64
    call $line_fragment
    drop
    i32.const 0
    local.set $index
    block $break137
      loop $loop137
        local.get $index
        i32.const 537200
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break137
        i32.const 2
        i32.const 65
        call $output_fragment
        drop
        i32.const 2
        local.get $index
        i32.const 4
        i32.mul
        i32.const 536688
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 2
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop137
      end
    end
    i32.const 2
    i32.const 66
    call $line_fragment
    drop
    i32.const 2
    i32.const 67
    call $line_fragment
    drop
    i32.const 0
    local.set $index
    block $break138
      loop $loop138
        local.get $index
        i32.const 536680
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break138
        i32.const 2
        local.get $index
        i32.const 4
        i32.mul
        i32.const 533608
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 2
        i32.const 68
        call $output_fragment
        drop
        i32.const 2
        local.get $index
        i32.const 4
        i32.mul
        i32.const 534632
        i32.add
        i32.load
        i32.const 4
        i32.mul
        call $output_integer
        drop
        i32.const 2
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop138
      end
    end
    i32.const 2
    i32.const 69
    call $line_fragment
    drop
    i32.const 3
    i32.const 82
    call $line_fragment
    drop
    i32.const 0
    local.set $index
    block $break139
      loop $loop139
        local.get $index
        i32.const 537200
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break139
        i32.const 3
        i32.const 1
        call $output_indent
        drop
        i32.const 3
        i32.const 83
        call $output_fragment
        drop
        i32.const 3
        local.get $index
        i32.const 4
        i32.mul
        i32.const 536688
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 3
        i32.const 84
        call $output_fragment
        drop
        i32.const 3
        local.get $index
        i32.const 4
        i32.mul
        i32.const 536688
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 0
        local.set $__tmp
        i32.const 537220
        local.get $__idx
        i32.store
        block $break140
          loop $loop140
            i32.const 537220
            i32.load
            local.get $index
            i32.const 4
            i32.mul
            i32.const 536944
            i32.add
            i32.load
            i32.lt_s
            i32.eqz
            br_if $break140
            i32.const 3
            i32.const 85
            call $output_fragment
            drop
            i32.const 537220
            i32.load
            i32.const 1
            i32.add
            local.set $__tmp
            i32.const 537220
            local.get $__idx
            i32.store
            br $loop140
          end
        end
        i32.const 3
        i32.const 86
        call $output_fragment
        drop
        i32.const 3
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop139
      end
    end
    i32.const 3
    i32.const 1
    call $output_indent
    drop
    i32.const 3
    i32.const 87
    call $output_fragment
    drop
    i32.const 3
    call $output_newline
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $local_offset (param $index i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $index
    i32.const 1
    i32.add
    i32.const 4
    i32.mul
    return
    i32.const 0
  )
  (func $round_frame (param $bytes i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    local.get $bytes
    i32.const 0
    i32.le_s
    if
      i32.const 0
      return
    end
    local.get $bytes
    i32.const 15
    i32.add
    i32.const 16
    i32.div_s
    i32.const 16
    i32.mul
    return
    i32.const 0
  )
  (func $emit_win_function (result i32)
    (local $index i32)
    (local $op i32)
    (local $frame i32)
    (local $depth i32)
    (local $argc i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $op
    i32.const 0
    local.set $frame
    i32.const 0
    local.set $depth
    i32.const 0
    local.set $argc
    i32.const 533596
    i32.load
    i32.const 4
    i32.mul
    call $round_frame
    local.set $frame
    i32.const 0
    local.set $depth
    i32.const 1
    call $output_newline
    drop
    i32.const 1
    i32.const 7
    call $output_fragment
    drop
    i32.const 1
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 1
    call $output_newline
    drop
    i32.const 1
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 1
    i32.const 8
    call $output_fragment
    drop
    i32.const 1
    call $output_newline
    drop
    i32.const 1
    i32.const 9
    call $line_fragment
    drop
    i32.const 1
    i32.const 10
    call $line_fragment
    drop
    local.get $frame
    i32.const 0
    i32.gt_s
    if
      i32.const 1
      i32.const 11
      call $output_fragment
      drop
      i32.const 1
      local.get $frame
      call $output_integer
      drop
      i32.const 1
      call $output_newline
      drop
    end
    i32.const 0
    local.set $index
    block $break143
      loop $loop143
        local.get $index
        i32.const 533600
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break143
        i32.const 1
        i32.const 12
        call $output_fragment
        drop
        i32.const 1
        local.get $index
        call $local_offset
        call $output_integer
        drop
        local.get $index
        i32.const 0
        i32.eq
        if
          i32.const 1
          i32.const 13
          call $output_fragment
          drop
        else
          local.get $index
          i32.const 1
          i32.eq
          if
            i32.const 1
            i32.const 14
            call $output_fragment
            drop
          else
            local.get $index
            i32.const 2
            i32.eq
            if
              i32.const 1
              i32.const 15
              call $output_fragment
              drop
            else
              i32.const 1
              i32.const 16
              call $output_fragment
              drop
            end
          end
        end
        i32.const 1
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop143
      end
    end
    i32.const 0
    local.set $index
    block $break147
      loop $loop147
        local.get $index
        i32.const 532568
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break147
        local.get $index
        i32.const 4
        i32.mul
        i32.const 270424
        i32.add
        i32.load
        local.set $op
        local.get $op
        i32.const 1
        i32.eq
        if
          i32.const 1
          i32.const 17
          call $output_fragment
          drop
          i32.const 1
          local.get $index
          i32.const 4
          i32.mul
          i32.const 335960
          i32.add
          i32.load
          call $output_integer
          drop
          i32.const 1
          call $output_newline
          drop
          i32.const 1
          i32.const 18
          call $line_fragment
          drop
          local.get $depth
          i32.const 1
          i32.add
          local.set $depth
        else
          local.get $op
          i32.const 2
          i32.eq
          if
            i32.const 1
            i32.const 19
            call $output_fragment
            drop
            i32.const 1
            local.get $index
            i32.const 4
            i32.mul
            i32.const 335960
            i32.add
            i32.load
            call $local_offset
            call $output_integer
            drop
            i32.const 1
            i32.const 20
            call $output_fragment
            drop
            i32.const 1
            call $output_newline
            drop
            i32.const 1
            i32.const 18
            call $line_fragment
            drop
            local.get $depth
            i32.const 1
            i32.add
            local.set $depth
          else
            local.get $op
            i32.const 3
            i32.eq
            if
              i32.const 1
              i32.const 21
              call $line_fragment
              drop
              i32.const 1
              i32.const 22
              call $output_fragment
              drop
              i32.const 1
              local.get $index
              i32.const 4
              i32.mul
              i32.const 335960
              i32.add
              i32.load
              call $local_offset
              call $output_integer
              drop
              i32.const 1
              i32.const 23
              call $output_fragment
              drop
              i32.const 1
              call $output_newline
              drop
              local.get $depth
              i32.const 1
              i32.sub
              local.set $depth
            else
              local.get $op
              i32.const 4
              i32.ge_s
              if
                local.get $op
                i32.const 8
                i32.le_s
                if
                  i32.const 1
                  i32.const 24
                  call $line_fragment
                  drop
                  i32.const 1
                  i32.const 21
                  call $line_fragment
                  drop
                  local.get $depth
                  i32.const 2
                  i32.sub
                  local.set $depth
                  local.get $op
                  i32.const 4
                  i32.eq
                  if
                    i32.const 1
                    i32.const 25
                    call $line_fragment
                    drop
                  else
                    local.get $op
                    i32.const 5
                    i32.eq
                    if
                      i32.const 1
                      i32.const 26
                      call $line_fragment
                      drop
                    else
                      local.get $op
                      i32.const 6
                      i32.eq
                      if
                        i32.const 1
                        i32.const 27
                        call $line_fragment
                        drop
                      else
                        i32.const 1
                        i32.const 28
                        call $line_fragment
                        drop
                        i32.const 1
                        i32.const 29
                        call $line_fragment
                        drop
                        local.get $op
                        i32.const 8
                        i32.eq
                        if
                          i32.const 1
                          i32.const 30
                          call $line_fragment
                          drop
                        end
                      end
                    end
                  end
                  i32.const 1
                  i32.const 18
                  call $line_fragment
                  drop
                  local.get $depth
                  i32.const 1
                  i32.add
                  local.set $depth
                else
                  local.get $op
                  i32.const 9
                  i32.eq
                  if
                    i32.const 1
                    i32.const 21
                    call $line_fragment
                    drop
                    i32.const 1
                    i32.const 31
                    call $line_fragment
                    drop
                    i32.const 1
                    i32.const 18
                    call $line_fragment
                    drop
                  else
                    local.get $op
                    i32.const 10
                    i32.eq
                    if
                      i32.const 1
                      i32.const 21
                      call $line_fragment
                      drop
                      i32.const 1
                      i32.const 32
                      call $line_fragment
                      drop
                      i32.const 1
                      i32.const 33
                      call $line_fragment
                      drop
                      i32.const 1
                      i32.const 34
                      call $line_fragment
                      drop
                      i32.const 1
                      i32.const 18
                      call $line_fragment
                      drop
                    else
                      local.get $op
                      i32.const 11
                      i32.ge_s
                      if
                        local.get $op
                        i32.const 16
                        i32.le_s
                        if
                          i32.const 1
                          i32.const 24
                          call $line_fragment
                          drop
                          i32.const 1
                          i32.const 21
                          call $line_fragment
                          drop
                          i32.const 1
                          i32.const 35
                          call $line_fragment
                          drop
                          i32.const 1
                          i32.const 36
                          call $output_fragment
                          drop
                          i32.const 1
                          local.get $op
                          call $put_condition
                          drop
                          i32.const 1
                          i32.const 37
                          call $output_fragment
                          drop
                          i32.const 1
                          call $output_newline
                          drop
                          i32.const 1
                          i32.const 34
                          call $line_fragment
                          drop
                          i32.const 1
                          i32.const 18
                          call $line_fragment
                          drop
                          local.get $depth
                          i32.const 1
                          i32.sub
                          local.set $depth
                        else
                          local.get $op
                          i32.const 17
                          i32.eq
                          if
                            local.get $index
                            i32.const 4
                            i32.mul
                            i32.const 335960
                            i32.add
                            i32.load
                            local.set $argc
                            local.get $argc
                            i32.const 4
                            i32.ge_s
                            if
                              i32.const 1
                              i32.const 38
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 3
                            i32.ge_s
                            if
                              i32.const 1
                              i32.const 39
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 2
                            i32.ge_s
                            if
                              i32.const 1
                              i32.const 40
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 1
                            i32.ge_s
                            if
                              i32.const 1
                              i32.const 41
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $depth
                            i32.const 2
                            i32.rem_s
                            i32.const 0
                            i32.eq
                            if
                              i32.const 1
                              i32.const 131
                              call $line_fragment
                              drop
                            else
                              i32.const 1
                              i32.const 132
                              call $line_fragment
                              drop
                            end
                            i32.const 1
                            i32.const 42
                            call $output_fragment
                            drop
                            i32.const 1
                            local.get $index
                            i32.const 4
                            i32.mul
                            i32.const 467032
                            i32.add
                            i32.load
                            call $output_name
                            drop
                            i32.const 1
                            call $output_newline
                            drop
                            local.get $depth
                            i32.const 2
                            i32.rem_s
                            i32.const 0
                            i32.eq
                            if
                              i32.const 1
                              i32.const 133
                              call $line_fragment
                              drop
                            else
                              i32.const 1
                              i32.const 134
                              call $line_fragment
                              drop
                            end
                            i32.const 1
                            i32.const 18
                            call $line_fragment
                            drop
                            local.get $depth
                            i32.const 1
                            i32.add
                            local.set $depth
                          else
                            local.get $op
                            i32.const 18
                            i32.eq
                            if
                              i32.const 1
                              i32.const 44
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            else
                              local.get $op
                              i32.const 19
                              i32.eq
                              if
                                i32.const 1
                                i32.const 21
                                call $line_fragment
                                drop
                                i32.const 1
                                i32.const 45
                                call $output_fragment
                                drop
                                i32.const 1
                                i32.const 533604
                                i32.load
                                call $output_name
                                drop
                                i32.const 1
                                i32.const 46
                                call $output_fragment
                                drop
                                i32.const 1
                                call $output_newline
                                drop
                                local.get $depth
                                i32.const 1
                                i32.sub
                                local.set $depth
                              else
                                local.get $op
                                i32.const 20
                                i32.eq
                                if
                                  i32.const 1
                                  i32.const 21
                                  call $line_fragment
                                  drop
                                  i32.const 1
                                  i32.const 32
                                  call $line_fragment
                                  drop
                                  i32.const 1
                                  i32.const 47
                                  call $output_fragment
                                  drop
                                  i32.const 1
                                  i32.const 533604
                                  i32.load
                                  call $output_name
                                  drop
                                  i32.const 1
                                  i32.const 48
                                  call $output_fragment
                                  drop
                                  i32.const 1
                                  local.get $index
                                  i32.const 4
                                  i32.mul
                                  i32.const 335960
                                  i32.add
                                  i32.load
                                  call $output_integer
                                  drop
                                  i32.const 1
                                  call $output_newline
                                  drop
                                  local.get $depth
                                  i32.const 1
                                  i32.sub
                                  local.set $depth
                                else
                                  local.get $op
                                  i32.const 21
                                  i32.eq
                                  if
                                    i32.const 1
                                    i32.const 45
                                    call $output_fragment
                                    drop
                                    i32.const 1
                                    i32.const 533604
                                    i32.load
                                    call $output_name
                                    drop
                                    i32.const 1
                                    i32.const 49
                                    call $output_fragment
                                    drop
                                    i32.const 1
                                    local.get $index
                                    i32.const 4
                                    i32.mul
                                    i32.const 335960
                                    i32.add
                                    i32.load
                                    call $output_integer
                                    drop
                                    i32.const 1
                                    call $output_newline
                                    drop
                                    i32.const 1
                                    i32.const 50
                                    call $output_fragment
                                    drop
                                    i32.const 1
                                    i32.const 533604
                                    i32.load
                                    call $output_name
                                    drop
                                    i32.const 1
                                    i32.const 48
                                    call $output_fragment
                                    drop
                                    i32.const 1
                                    local.get $index
                                    i32.const 4
                                    i32.mul
                                    i32.const 335960
                                    i32.add
                                    i32.load
                                    call $output_integer
                                    drop
                                    i32.const 1
                                    i32.const 8
                                    call $output_fragment
                                    drop
                                    i32.const 1
                                    call $output_newline
                                    drop
                                  else
                                    local.get $op
                                    i32.const 22
                                    i32.eq
                                    if
                                      i32.const 1
                                      i32.const 50
                                      call $output_fragment
                                      drop
                                      i32.const 1
                                      i32.const 533604
                                      i32.load
                                      call $output_name
                                      drop
                                      local.get $index
                                      i32.const 4
                                      i32.mul
                                      i32.const 401496
                                      i32.add
                                      i32.load
                                      i32.const 0
                                      i32.ne
                                      if
                                        i32.const 1
                                        i32.const 49
                                        call $output_fragment
                                        drop
                                      else
                                        i32.const 1
                                        i32.const 48
                                        call $output_fragment
                                        drop
                                      end
                                      i32.const 1
                                      local.get $index
                                      i32.const 4
                                      i32.mul
                                      i32.const 335960
                                      i32.add
                                      i32.load
                                      call $output_integer
                                      drop
                                      i32.const 1
                                      i32.const 8
                                      call $output_fragment
                                      drop
                                      i32.const 1
                                      call $output_newline
                                      drop
                                    else
                                      local.get $op
                                      i32.const 23
                                      i32.eq
                                      if
                                        i32.const 1
                                        i32.const 50
                                        call $output_fragment
                                        drop
                                        i32.const 1
                                        i32.const 533604
                                        i32.load
                                        call $output_name
                                        drop
                                        i32.const 1
                                        i32.const 51
                                        call $output_fragment
                                        drop
                                        i32.const 1
                                        local.get $index
                                        i32.const 4
                                        i32.mul
                                        i32.const 335960
                                        i32.add
                                        i32.load
                                        call $output_integer
                                        drop
                                        i32.const 1
                                        i32.const 8
                                        call $output_fragment
                                        drop
                                        i32.const 1
                                        call $output_newline
                                        drop
                                      else
                                        local.get $op
                                        i32.const 24
                                        i32.eq
                                        if
                                          i32.const 1
                                          i32.const 21
                                          call $line_fragment
                                          drop
                                          i32.const 1
                                          i32.const 32
                                          call $line_fragment
                                          drop
                                          i32.const 1
                                          i32.const 47
                                          call $output_fragment
                                          drop
                                          i32.const 1
                                          i32.const 533604
                                          i32.load
                                          call $output_name
                                          drop
                                          i32.const 1
                                          i32.const 52
                                          call $output_fragment
                                          drop
                                          i32.const 1
                                          local.get $index
                                          i32.const 4
                                          i32.mul
                                          i32.const 335960
                                          i32.add
                                          i32.load
                                          call $output_integer
                                          drop
                                          i32.const 1
                                          call $output_newline
                                          drop
                                          local.get $depth
                                          i32.const 1
                                          i32.sub
                                          local.set $depth
                                        else
                                          local.get $op
                                          i32.const 25
                                          i32.eq
                                          if
                                            i32.const 1
                                            i32.const 45
                                            call $output_fragment
                                            drop
                                            i32.const 1
                                            i32.const 533604
                                            i32.load
                                            call $output_name
                                            drop
                                            i32.const 1
                                            i32.const 51
                                            call $output_fragment
                                            drop
                                            i32.const 1
                                            local.get $index
                                            i32.const 4
                                            i32.mul
                                            i32.const 335960
                                            i32.add
                                            i32.load
                                            call $output_integer
                                            drop
                                            i32.const 1
                                            call $output_newline
                                            drop
                                            i32.const 1
                                            i32.const 50
                                            call $output_fragment
                                            drop
                                            i32.const 1
                                            i32.const 533604
                                            i32.load
                                            call $output_name
                                            drop
                                            i32.const 1
                                            i32.const 52
                                            call $output_fragment
                                            drop
                                            i32.const 1
                                            local.get $index
                                            i32.const 4
                                            i32.mul
                                            i32.const 335960
                                            i32.add
                                            i32.load
                                            call $output_integer
                                            drop
                                            i32.const 1
                                            i32.const 8
                                            call $output_fragment
                                            drop
                                            i32.const 1
                                            call $output_newline
                                            drop
                                          else
                                            local.get $op
                                            i32.const 26
                                            i32.eq
                                            if
                                              i32.const 1
                                              i32.const 45
                                              call $output_fragment
                                              drop
                                              i32.const 1
                                              i32.const 533604
                                              i32.load
                                              call $output_name
                                              drop
                                              i32.const 1
                                              i32.const 52
                                              call $output_fragment
                                              drop
                                              i32.const 1
                                              local.get $index
                                              i32.const 4
                                              i32.mul
                                              i32.const 335960
                                              i32.add
                                              i32.load
                                              call $output_integer
                                              drop
                                              i32.const 1
                                              call $output_newline
                                              drop
                                            else
                                              local.get $op
                                              i32.const 27
                                              i32.eq
                                              if
                                                i32.const 1
                                                i32.const 59
                                                call $output_fragment
                                                drop
                                                i32.const 1
                                                local.get $index
                                                i32.const 4
                                                i32.mul
                                                i32.const 335960
                                                i32.add
                                                i32.load
                                                i32.const 4
                                                i32.mul
                                                i32.const 533608
                                                i32.add
                                                i32.load
                                                call $output_name
                                                drop
                                                i32.const 1
                                                i32.const 58
                                                call $output_fragment
                                                drop
                                                i32.const 1
                                                call $output_newline
                                                drop
                                                i32.const 1
                                                i32.const 18
                                                call $line_fragment
                                                drop
                                                local.get $depth
                                                i32.const 1
                                                i32.add
                                                local.set $depth
                                              else
                                                local.get $op
                                                i32.const 28
                                                i32.eq
                                                if
                                                  i32.const 1
                                                  i32.const 21
                                                  call $line_fragment
                                                  drop
                                                  i32.const 1
                                                  i32.const 60
                                                  call $output_fragment
                                                  drop
                                                  i32.const 1
                                                  local.get $index
                                                  i32.const 4
                                                  i32.mul
                                                  i32.const 335960
                                                  i32.add
                                                  i32.load
                                                  i32.const 4
                                                  i32.mul
                                                  i32.const 533608
                                                  i32.add
                                                  i32.load
                                                  call $output_name
                                                  drop
                                                  i32.const 1
                                                  i32.const 61
                                                  call $output_fragment
                                                  drop
                                                  i32.const 1
                                                  call $output_newline
                                                  drop
                                                  local.get $depth
                                                  i32.const 1
                                                  i32.sub
                                                  local.set $depth
                                                else
                                                  local.get $op
                                                  i32.const 29
                                                  i32.eq
                                                  if
                                                    i32.const 1
                                                    i32.const 41
                                                    call $line_fragment
                                                    drop
                                                    i32.const 1
                                                    i32.const 57
                                                    call $output_fragment
                                                    drop
                                                    i32.const 1
                                                    local.get $index
                                                    i32.const 4
                                                    i32.mul
                                                    i32.const 335960
                                                    i32.add
                                                    i32.load
                                                    i32.const 4
                                                    i32.mul
                                                    i32.const 533608
                                                    i32.add
                                                    i32.load
                                                    call $output_name
                                                    drop
                                                    i32.const 1
                                                    i32.const 58
                                                    call $output_fragment
                                                    drop
                                                    i32.const 1
                                                    call $output_newline
                                                    drop
                                                    i32.const 1
                                                    i32.const 62
                                                    call $line_fragment
                                                    drop
                                                    i32.const 1
                                                    i32.const 18
                                                    call $line_fragment
                                                    drop
                                                  else
                                                    local.get $op
                                                    i32.const 30
                                                    i32.eq
                                                    if
                                                      i32.const 1
                                                      i32.const 21
                                                      call $line_fragment
                                                      drop
                                                      i32.const 1
                                                      i32.const 41
                                                      call $line_fragment
                                                      drop
                                                      i32.const 1
                                                      i32.const 57
                                                      call $output_fragment
                                                      drop
                                                      i32.const 1
                                                      local.get $index
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 335960
                                                      i32.add
                                                      i32.load
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 533608
                                                      i32.add
                                                      i32.load
                                                      call $output_name
                                                      drop
                                                      i32.const 1
                                                      i32.const 58
                                                      call $output_fragment
                                                      drop
                                                      i32.const 1
                                                      call $output_newline
                                                      drop
                                                      i32.const 1
                                                      i32.const 63
                                                      call $line_fragment
                                                      drop
                                                      local.get $depth
                                                      i32.const 2
                                                      i32.sub
                                                      local.set $depth
                                                    end
                                                  end
                                                end
                                              end
                                            end
                                          end
                                        end
                                      end
                                    end
                                  end
                                end
                              end
                            end
                          end
                        end
                      end
                    end
                  end
                end
              end
            end
          end
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop147
      end
    end
    local.get $depth
    i32.const 0
    i32.ne
    if
      i32.const 9301
      call $fail
      drop
    end
    i32.const 1
    i32.const 53
    call $line_fragment
    drop
    i32.const 1
    i32.const 50
    call $output_fragment
    drop
    i32.const 1
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 1
    i32.const 46
    call $output_fragment
    drop
    i32.const 1
    i32.const 8
    call $output_fragment
    drop
    i32.const 1
    call $output_newline
    drop
    i32.const 1
    i32.const 54
    call $line_fragment
    drop
    i32.const 1
    i32.const 55
    call $line_fragment
    drop
    i32.const 1
    i32.const 56
    call $line_fragment
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $emit_host_function (result i32)
    (local $index i32)
    (local $op i32)
    (local $frame i32)
    (local $depth i32)
    (local $argc i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $op
    i32.const 0
    local.set $frame
    i32.const 0
    local.set $depth
    i32.const 0
    local.set $argc
    i32.const 533596
    i32.load
    i32.const 4
    i32.mul
    call $round_frame
    local.set $frame
    i32.const 0
    local.set $depth
    i32.const 2
    call $output_newline
    drop
    i32.const 2
    i32.const 70
    call $output_fragment
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    call $output_newline
    drop
    i32.const 2
    i32.const 78
    call $output_fragment
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    i32.const 79
    call $output_fragment
    drop
    i32.const 2
    call $output_newline
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    i32.const 8
    call $output_fragment
    drop
    i32.const 2
    call $output_newline
    drop
    i32.const 2
    i32.const 9
    call $line_fragment
    drop
    i32.const 2
    i32.const 10
    call $line_fragment
    drop
    local.get $frame
    i32.const 0
    i32.gt_s
    if
      i32.const 2
      i32.const 11
      call $output_fragment
      drop
      i32.const 2
      local.get $frame
      call $output_integer
      drop
      i32.const 2
      call $output_newline
      drop
    end
    i32.const 0
    local.set $index
    block $break184
      loop $loop184
        local.get $index
        i32.const 533600
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break184
        i32.const 2
        i32.const 72
        call $output_fragment
        drop
        i32.const 2
        local.get $index
        call $local_offset
        call $output_integer
        drop
        i32.const 2
        i32.const 20
        call $output_fragment
        drop
        i32.const 2
        i32.const 44
        call $output_char
        drop
        i32.const 2
        i32.const 32
        call $output_char
        drop
        i32.const 2
        i32.const 135
        local.get $index
        i32.add
        call $output_fragment
        drop
        i32.const 2
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop184
      end
    end
    i32.const 0
    local.set $index
    block $break185
      loop $loop185
        local.get $index
        i32.const 532568
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break185
        local.get $index
        i32.const 4
        i32.mul
        i32.const 270424
        i32.add
        i32.load
        local.set $op
        local.get $op
        i32.const 1
        i32.eq
        if
          i32.const 2
          i32.const 17
          call $output_fragment
          drop
          i32.const 2
          local.get $index
          i32.const 4
          i32.mul
          i32.const 335960
          i32.add
          i32.load
          call $output_integer
          drop
          i32.const 2
          call $output_newline
          drop
          i32.const 2
          i32.const 18
          call $line_fragment
          drop
          local.get $depth
          i32.const 1
          i32.add
          local.set $depth
        else
          local.get $op
          i32.const 2
          i32.eq
          if
            i32.const 2
            i32.const 71
            call $output_fragment
            drop
            i32.const 2
            local.get $index
            i32.const 4
            i32.mul
            i32.const 335960
            i32.add
            i32.load
            call $local_offset
            call $output_integer
            drop
            i32.const 2
            i32.const 20
            call $output_fragment
            drop
            i32.const 2
            call $output_newline
            drop
            i32.const 2
            i32.const 18
            call $line_fragment
            drop
            local.get $depth
            i32.const 1
            i32.add
            local.set $depth
          else
            local.get $op
            i32.const 3
            i32.eq
            if
              i32.const 2
              i32.const 21
              call $line_fragment
              drop
              i32.const 2
              i32.const 72
              call $output_fragment
              drop
              i32.const 2
              local.get $index
              i32.const 4
              i32.mul
              i32.const 335960
              i32.add
              i32.load
              call $local_offset
              call $output_integer
              drop
              i32.const 2
              i32.const 23
              call $output_fragment
              drop
              i32.const 2
              call $output_newline
              drop
              local.get $depth
              i32.const 1
              i32.sub
              local.set $depth
            else
              local.get $op
              i32.const 4
              i32.ge_s
              if
                local.get $op
                i32.const 8
                i32.le_s
                if
                  i32.const 2
                  i32.const 24
                  call $line_fragment
                  drop
                  i32.const 2
                  i32.const 21
                  call $line_fragment
                  drop
                  local.get $depth
                  i32.const 2
                  i32.sub
                  local.set $depth
                  local.get $op
                  i32.const 4
                  i32.eq
                  if
                    i32.const 2
                    i32.const 25
                    call $line_fragment
                    drop
                  else
                    local.get $op
                    i32.const 5
                    i32.eq
                    if
                      i32.const 2
                      i32.const 26
                      call $line_fragment
                      drop
                    else
                      local.get $op
                      i32.const 6
                      i32.eq
                      if
                        i32.const 2
                        i32.const 27
                        call $line_fragment
                        drop
                      else
                        i32.const 2
                        i32.const 28
                        call $line_fragment
                        drop
                        i32.const 2
                        i32.const 29
                        call $line_fragment
                        drop
                        local.get $op
                        i32.const 8
                        i32.eq
                        if
                          i32.const 2
                          i32.const 30
                          call $line_fragment
                          drop
                        end
                      end
                    end
                  end
                  i32.const 2
                  i32.const 18
                  call $line_fragment
                  drop
                  local.get $depth
                  i32.const 1
                  i32.add
                  local.set $depth
                else
                  local.get $op
                  i32.const 9
                  i32.eq
                  if
                    i32.const 2
                    i32.const 21
                    call $line_fragment
                    drop
                    i32.const 2
                    i32.const 31
                    call $line_fragment
                    drop
                    i32.const 2
                    i32.const 18
                    call $line_fragment
                    drop
                  else
                    local.get $op
                    i32.const 10
                    i32.eq
                    if
                      i32.const 2
                      i32.const 21
                      call $line_fragment
                      drop
                      i32.const 2
                      i32.const 32
                      call $line_fragment
                      drop
                      i32.const 2
                      i32.const 33
                      call $line_fragment
                      drop
                      i32.const 2
                      i32.const 34
                      call $line_fragment
                      drop
                      i32.const 2
                      i32.const 18
                      call $line_fragment
                      drop
                    else
                      local.get $op
                      i32.const 11
                      i32.ge_s
                      if
                        local.get $op
                        i32.const 16
                        i32.le_s
                        if
                          i32.const 2
                          i32.const 24
                          call $line_fragment
                          drop
                          i32.const 2
                          i32.const 21
                          call $line_fragment
                          drop
                          i32.const 2
                          i32.const 35
                          call $line_fragment
                          drop
                          i32.const 2
                          i32.const 36
                          call $output_fragment
                          drop
                          i32.const 2
                          local.get $op
                          call $put_condition
                          drop
                          i32.const 2
                          i32.const 37
                          call $output_fragment
                          drop
                          i32.const 2
                          call $output_newline
                          drop
                          i32.const 2
                          i32.const 34
                          call $line_fragment
                          drop
                          i32.const 2
                          i32.const 18
                          call $line_fragment
                          drop
                          local.get $depth
                          i32.const 1
                          i32.sub
                          local.set $depth
                        else
                          local.get $op
                          i32.const 17
                          i32.eq
                          if
                            local.get $index
                            i32.const 4
                            i32.mul
                            i32.const 335960
                            i32.add
                            i32.load
                            local.set $argc
                            local.get $argc
                            i32.const 4
                            i32.ge_s
                            if
                              i32.const 2
                              i32.const 153
                              call $output_fragment
                              drop
                              i32.const 2
                              i32.const 146
                              call $output_fragment
                              drop
                              i32.const 2
                              call $output_newline
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 3
                            i32.ge_s
                            if
                              i32.const 2
                              i32.const 153
                              call $output_fragment
                              drop
                              i32.const 2
                              i32.const 145
                              call $output_fragment
                              drop
                              i32.const 2
                              call $output_newline
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 2
                            i32.ge_s
                            if
                              i32.const 2
                              i32.const 153
                              call $output_fragment
                              drop
                              i32.const 2
                              i32.const 144
                              call $output_fragment
                              drop
                              i32.const 2
                              call $output_newline
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $argc
                            i32.const 1
                            i32.ge_s
                            if
                              i32.const 2
                              i32.const 153
                              call $output_fragment
                              drop
                              i32.const 2
                              i32.const 143
                              call $output_fragment
                              drop
                              i32.const 2
                              call $output_newline
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            end
                            local.get $depth
                            i32.const 2
                            i32.rem_s
                            i32.const 0
                            i32.ne
                            if
                              i32.const 2
                              i32.const 154
                              call $line_fragment
                              drop
                            end
                            i32.const 2
                            i32.const 151
                            call $line_fragment
                            drop
                            i32.const 2
                            i32.const 42
                            call $output_fragment
                            drop
                            i32.const 2
                            local.get $index
                            i32.const 4
                            i32.mul
                            i32.const 467032
                            i32.add
                            i32.load
                            call $output_name
                            drop
                            i32.const 2
                            call $output_newline
                            drop
                            local.get $depth
                            i32.const 2
                            i32.rem_s
                            i32.const 0
                            i32.ne
                            if
                              i32.const 2
                              i32.const 44
                              call $line_fragment
                              drop
                            end
                            i32.const 2
                            i32.const 18
                            call $line_fragment
                            drop
                            local.get $depth
                            i32.const 1
                            i32.add
                            local.set $depth
                          else
                            local.get $op
                            i32.const 18
                            i32.eq
                            if
                              i32.const 2
                              i32.const 44
                              call $line_fragment
                              drop
                              local.get $depth
                              i32.const 1
                              i32.sub
                              local.set $depth
                            else
                              local.get $op
                              i32.const 19
                              i32.eq
                              if
                                i32.const 2
                                i32.const 21
                                call $line_fragment
                                drop
                                i32.const 2
                                i32.const 45
                                call $output_fragment
                                drop
                                i32.const 2
                                i32.const 533604
                                i32.load
                                call $output_name
                                drop
                                i32.const 2
                                i32.const 46
                                call $output_fragment
                                drop
                                i32.const 2
                                call $output_newline
                                drop
                                local.get $depth
                                i32.const 1
                                i32.sub
                                local.set $depth
                              else
                                local.get $op
                                i32.const 20
                                i32.eq
                                if
                                  i32.const 2
                                  i32.const 21
                                  call $line_fragment
                                  drop
                                  i32.const 2
                                  i32.const 32
                                  call $line_fragment
                                  drop
                                  i32.const 2
                                  i32.const 47
                                  call $output_fragment
                                  drop
                                  i32.const 2
                                  i32.const 533604
                                  i32.load
                                  call $output_name
                                  drop
                                  i32.const 2
                                  i32.const 48
                                  call $output_fragment
                                  drop
                                  i32.const 2
                                  local.get $index
                                  i32.const 4
                                  i32.mul
                                  i32.const 335960
                                  i32.add
                                  i32.load
                                  call $output_integer
                                  drop
                                  i32.const 2
                                  call $output_newline
                                  drop
                                  local.get $depth
                                  i32.const 1
                                  i32.sub
                                  local.set $depth
                                else
                                  local.get $op
                                  i32.const 21
                                  i32.eq
                                  if
                                    i32.const 2
                                    i32.const 45
                                    call $output_fragment
                                    drop
                                    i32.const 2
                                    i32.const 533604
                                    i32.load
                                    call $output_name
                                    drop
                                    i32.const 2
                                    i32.const 49
                                    call $output_fragment
                                    drop
                                    i32.const 2
                                    local.get $index
                                    i32.const 4
                                    i32.mul
                                    i32.const 335960
                                    i32.add
                                    i32.load
                                    call $output_integer
                                    drop
                                    i32.const 2
                                    call $output_newline
                                    drop
                                    i32.const 2
                                    i32.const 50
                                    call $output_fragment
                                    drop
                                    i32.const 2
                                    i32.const 533604
                                    i32.load
                                    call $output_name
                                    drop
                                    i32.const 2
                                    i32.const 48
                                    call $output_fragment
                                    drop
                                    i32.const 2
                                    local.get $index
                                    i32.const 4
                                    i32.mul
                                    i32.const 335960
                                    i32.add
                                    i32.load
                                    call $output_integer
                                    drop
                                    i32.const 2
                                    i32.const 8
                                    call $output_fragment
                                    drop
                                    i32.const 2
                                    call $output_newline
                                    drop
                                  else
                                    local.get $op
                                    i32.const 22
                                    i32.eq
                                    if
                                      i32.const 2
                                      i32.const 50
                                      call $output_fragment
                                      drop
                                      i32.const 2
                                      i32.const 533604
                                      i32.load
                                      call $output_name
                                      drop
                                      local.get $index
                                      i32.const 4
                                      i32.mul
                                      i32.const 401496
                                      i32.add
                                      i32.load
                                      i32.const 0
                                      i32.ne
                                      if
                                        i32.const 2
                                        i32.const 49
                                        call $output_fragment
                                        drop
                                      else
                                        i32.const 2
                                        i32.const 48
                                        call $output_fragment
                                        drop
                                      end
                                      i32.const 2
                                      local.get $index
                                      i32.const 4
                                      i32.mul
                                      i32.const 335960
                                      i32.add
                                      i32.load
                                      call $output_integer
                                      drop
                                      i32.const 2
                                      i32.const 8
                                      call $output_fragment
                                      drop
                                      i32.const 2
                                      call $output_newline
                                      drop
                                    else
                                      local.get $op
                                      i32.const 23
                                      i32.eq
                                      if
                                        i32.const 2
                                        i32.const 50
                                        call $output_fragment
                                        drop
                                        i32.const 2
                                        i32.const 533604
                                        i32.load
                                        call $output_name
                                        drop
                                        i32.const 2
                                        i32.const 51
                                        call $output_fragment
                                        drop
                                        i32.const 2
                                        local.get $index
                                        i32.const 4
                                        i32.mul
                                        i32.const 335960
                                        i32.add
                                        i32.load
                                        call $output_integer
                                        drop
                                        i32.const 2
                                        i32.const 8
                                        call $output_fragment
                                        drop
                                        i32.const 2
                                        call $output_newline
                                        drop
                                      else
                                        local.get $op
                                        i32.const 24
                                        i32.eq
                                        if
                                          i32.const 2
                                          i32.const 21
                                          call $line_fragment
                                          drop
                                          i32.const 2
                                          i32.const 32
                                          call $line_fragment
                                          drop
                                          i32.const 2
                                          i32.const 47
                                          call $output_fragment
                                          drop
                                          i32.const 2
                                          i32.const 533604
                                          i32.load
                                          call $output_name
                                          drop
                                          i32.const 2
                                          i32.const 52
                                          call $output_fragment
                                          drop
                                          i32.const 2
                                          local.get $index
                                          i32.const 4
                                          i32.mul
                                          i32.const 335960
                                          i32.add
                                          i32.load
                                          call $output_integer
                                          drop
                                          i32.const 2
                                          call $output_newline
                                          drop
                                          local.get $depth
                                          i32.const 1
                                          i32.sub
                                          local.set $depth
                                        else
                                          local.get $op
                                          i32.const 25
                                          i32.eq
                                          if
                                            i32.const 2
                                            i32.const 45
                                            call $output_fragment
                                            drop
                                            i32.const 2
                                            i32.const 533604
                                            i32.load
                                            call $output_name
                                            drop
                                            i32.const 2
                                            i32.const 51
                                            call $output_fragment
                                            drop
                                            i32.const 2
                                            local.get $index
                                            i32.const 4
                                            i32.mul
                                            i32.const 335960
                                            i32.add
                                            i32.load
                                            call $output_integer
                                            drop
                                            i32.const 2
                                            call $output_newline
                                            drop
                                            i32.const 2
                                            i32.const 50
                                            call $output_fragment
                                            drop
                                            i32.const 2
                                            i32.const 533604
                                            i32.load
                                            call $output_name
                                            drop
                                            i32.const 2
                                            i32.const 52
                                            call $output_fragment
                                            drop
                                            i32.const 2
                                            local.get $index
                                            i32.const 4
                                            i32.mul
                                            i32.const 335960
                                            i32.add
                                            i32.load
                                            call $output_integer
                                            drop
                                            i32.const 2
                                            i32.const 8
                                            call $output_fragment
                                            drop
                                            i32.const 2
                                            call $output_newline
                                            drop
                                          else
                                            local.get $op
                                            i32.const 26
                                            i32.eq
                                            if
                                              i32.const 2
                                              i32.const 45
                                              call $output_fragment
                                              drop
                                              i32.const 2
                                              i32.const 533604
                                              i32.load
                                              call $output_name
                                              drop
                                              i32.const 2
                                              i32.const 52
                                              call $output_fragment
                                              drop
                                              i32.const 2
                                              local.get $index
                                              i32.const 4
                                              i32.mul
                                              i32.const 335960
                                              i32.add
                                              i32.load
                                              call $output_integer
                                              drop
                                              i32.const 2
                                              call $output_newline
                                              drop
                                            else
                                              local.get $op
                                              i32.const 27
                                              i32.eq
                                              if
                                                i32.const 2
                                                i32.const 74
                                                call $output_fragment
                                                drop
                                                i32.const 2
                                                local.get $index
                                                i32.const 4
                                                i32.mul
                                                i32.const 335960
                                                i32.add
                                                i32.load
                                                i32.const 4
                                                i32.mul
                                                i32.const 533608
                                                i32.add
                                                i32.load
                                                call $output_name
                                                drop
                                                i32.const 2
                                                i32.const 58
                                                call $output_fragment
                                                drop
                                                i32.const 2
                                                call $output_newline
                                                drop
                                                i32.const 2
                                                i32.const 18
                                                call $line_fragment
                                                drop
                                                local.get $depth
                                                i32.const 1
                                                i32.add
                                                local.set $depth
                                              else
                                                local.get $op
                                                i32.const 28
                                                i32.eq
                                                if
                                                  i32.const 2
                                                  i32.const 21
                                                  call $line_fragment
                                                  drop
                                                  i32.const 2
                                                  i32.const 75
                                                  call $output_fragment
                                                  drop
                                                  i32.const 2
                                                  local.get $index
                                                  i32.const 4
                                                  i32.mul
                                                  i32.const 335960
                                                  i32.add
                                                  i32.load
                                                  i32.const 4
                                                  i32.mul
                                                  i32.const 533608
                                                  i32.add
                                                  i32.load
                                                  call $output_name
                                                  drop
                                                  i32.const 2
                                                  i32.const 61
                                                  call $output_fragment
                                                  drop
                                                  i32.const 2
                                                  call $output_newline
                                                  drop
                                                  local.get $depth
                                                  i32.const 1
                                                  i32.sub
                                                  local.set $depth
                                                else
                                                  local.get $op
                                                  i32.const 29
                                                  i32.eq
                                                  if
                                                    i32.const 2
                                                    i32.const 41
                                                    call $line_fragment
                                                    drop
                                                    i32.const 2
                                                    i32.const 73
                                                    call $output_fragment
                                                    drop
                                                    i32.const 2
                                                    local.get $index
                                                    i32.const 4
                                                    i32.mul
                                                    i32.const 335960
                                                    i32.add
                                                    i32.load
                                                    i32.const 4
                                                    i32.mul
                                                    i32.const 533608
                                                    i32.add
                                                    i32.load
                                                    call $output_name
                                                    drop
                                                    i32.const 2
                                                    i32.const 58
                                                    call $output_fragment
                                                    drop
                                                    i32.const 2
                                                    call $output_newline
                                                    drop
                                                    i32.const 2
                                                    i32.const 76
                                                    call $line_fragment
                                                    drop
                                                    i32.const 2
                                                    i32.const 18
                                                    call $line_fragment
                                                    drop
                                                  else
                                                    local.get $op
                                                    i32.const 30
                                                    i32.eq
                                                    if
                                                      i32.const 2
                                                      i32.const 21
                                                      call $line_fragment
                                                      drop
                                                      i32.const 2
                                                      i32.const 41
                                                      call $line_fragment
                                                      drop
                                                      i32.const 2
                                                      i32.const 73
                                                      call $output_fragment
                                                      drop
                                                      i32.const 2
                                                      local.get $index
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 335960
                                                      i32.add
                                                      i32.load
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 533608
                                                      i32.add
                                                      i32.load
                                                      call $output_name
                                                      drop
                                                      i32.const 2
                                                      i32.const 58
                                                      call $output_fragment
                                                      drop
                                                      i32.const 2
                                                      call $output_newline
                                                      drop
                                                      i32.const 2
                                                      i32.const 77
                                                      call $line_fragment
                                                      drop
                                                      local.get $depth
                                                      i32.const 2
                                                      i32.sub
                                                      local.set $depth
                                                    end
                                                  end
                                                end
                                              end
                                            end
                                          end
                                        end
                                      end
                                    end
                                  end
                                end
                              end
                            end
                          end
                        end
                      end
                    end
                  end
                end
              end
            end
          end
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop185
      end
    end
    local.get $depth
    i32.const 0
    i32.ne
    if
      i32.const 9302
      call $fail
      drop
    end
    i32.const 2
    i32.const 53
    call $line_fragment
    drop
    i32.const 2
    i32.const 50
    call $output_fragment
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    i32.const 46
    call $output_fragment
    drop
    i32.const 2
    i32.const 8
    call $output_fragment
    drop
    i32.const 2
    call $output_newline
    drop
    i32.const 2
    i32.const 54
    call $line_fragment
    drop
    i32.const 2
    i32.const 55
    call $line_fragment
    drop
    i32.const 2
    i32.const 56
    call $line_fragment
    drop
    i32.const 2
    i32.const 80
    call $output_fragment
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    i32.const 81
    call $output_fragment
    drop
    i32.const 2
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 2
    call $output_newline
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $wat_line_fragment (param $indent i32) (param $fragment i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 3
    local.get $indent
    call $output_indent
    drop
    i32.const 3
    local.get $fragment
    call $output_fragment
    drop
    i32.const 3
    call $output_newline
    return
    i32.const 0
  )
  (func $wat_line_number (param $indent i32) (param $fragment i32) (param $value i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 3
    local.get $indent
    call $output_indent
    drop
    i32.const 3
    local.get $fragment
    call $output_fragment
    drop
    i32.const 3
    local.get $value
    call $output_integer
    drop
    i32.const 3
    call $output_newline
    return
    i32.const 0
  )
  (func $wat_line_name (param $indent i32) (param $fragment i32) (param $name i32) (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 3
    local.get $indent
    call $output_indent
    drop
    i32.const 3
    local.get $fragment
    call $output_fragment
    drop
    i32.const 3
    local.get $name
    call $output_name
    drop
    i32.const 3
    call $output_newline
    return
    i32.const 0
  )
  (func $emit_wat_function (result i32)
    (local $index i32)
    (local $op i32)
    (local $indent i32)
    (local $global i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    i32.const 0
    local.set $op
    i32.const 0
    local.set $indent
    i32.const 0
    local.set $global
    i32.const 2
    local.set $indent
    i32.const 3
    i32.const 1
    call $output_indent
    drop
    i32.const 3
    i32.const 88
    call $output_fragment
    drop
    i32.const 3
    i32.const 533604
    i32.load
    call $output_name
    drop
    i32.const 533604
    i32.load
    call $is_main_name
    i32.const 0
    i32.ne
    if
      i32.const 3
      i32.const 89
      call $output_fragment
      drop
    end
    i32.const 0
    local.set $index
    block $break222
      loop $loop222
        local.get $index
        i32.const 533600
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break222
        i32.const 3
        i32.const 90
        call $output_fragment
        drop
        i32.const 3
        local.get $index
        i32.const 4
        i32.mul
        i32.const 532572
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 3
        i32.const 91
        call $output_fragment
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop222
      end
    end
    i32.const 3
    i32.const 92
    call $output_fragment
    drop
    i32.const 3
    call $output_newline
    drop
    i32.const 533600
    i32.load
    local.set $index
    block $break223
      loop $loop223
        local.get $index
        i32.const 533596
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break223
        i32.const 3
        local.get $indent
        call $output_indent
        drop
        i32.const 3
        i32.const 93
        call $output_fragment
        drop
        i32.const 3
        local.get $index
        i32.const 4
        i32.mul
        i32.const 532572
        i32.add
        i32.load
        call $output_name
        drop
        i32.const 3
        i32.const 91
        call $output_fragment
        drop
        i32.const 3
        call $output_newline
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop223
      end
    end
    local.get $indent
    i32.const 94
    call $wat_line_fragment
    drop
    local.get $indent
    i32.const 95
    call $wat_line_fragment
    drop
    i32.const 0
    local.set $index
    block $break224
      loop $loop224
        local.get $index
        i32.const 532568
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break224
        local.get $index
        i32.const 4
        i32.mul
        i32.const 270424
        i32.add
        i32.load
        local.set $op
        local.get $op
        i32.const 1
        i32.eq
        if
          local.get $indent
          i32.const 96
          local.get $index
          i32.const 4
          i32.mul
          i32.const 335960
          i32.add
          i32.load
          call $wat_line_number
          drop
        else
          local.get $op
          i32.const 2
          i32.eq
          if
            local.get $indent
            i32.const 97
            local.get $index
            i32.const 4
            i32.mul
            i32.const 335960
            i32.add
            i32.load
            i32.const 4
            i32.mul
            i32.const 532572
            i32.add
            i32.load
            call $wat_line_name
            drop
          else
            local.get $op
            i32.const 3
            i32.eq
            if
              local.get $indent
              i32.const 98
              local.get $index
              i32.const 4
              i32.mul
              i32.const 335960
              i32.add
              i32.load
              i32.const 4
              i32.mul
              i32.const 532572
              i32.add
              i32.load
              call $wat_line_name
              drop
            else
              local.get $op
              i32.const 4
              i32.eq
              if
                local.get $indent
                i32.const 99
                call $wat_line_fragment
                drop
              else
                local.get $op
                i32.const 5
                i32.eq
                if
                  local.get $indent
                  i32.const 100
                  call $wat_line_fragment
                  drop
                else
                  local.get $op
                  i32.const 6
                  i32.eq
                  if
                    local.get $indent
                    i32.const 101
                    call $wat_line_fragment
                    drop
                  else
                    local.get $op
                    i32.const 7
                    i32.eq
                    if
                      local.get $indent
                      i32.const 102
                      call $wat_line_fragment
                      drop
                    else
                      local.get $op
                      i32.const 8
                      i32.eq
                      if
                        local.get $indent
                        i32.const 103
                        call $wat_line_fragment
                        drop
                      else
                        local.get $op
                        i32.const 9
                        i32.eq
                        if
                          local.get $indent
                          i32.const 104
                          call $wat_line_fragment
                          drop
                          local.get $indent
                          i32.const 101
                          call $wat_line_fragment
                          drop
                        else
                          local.get $op
                          i32.const 10
                          i32.eq
                          if
                            local.get $indent
                            i32.const 105
                            call $wat_line_fragment
                            drop
                          else
                            local.get $op
                            i32.const 11
                            i32.eq
                            if
                              local.get $indent
                              i32.const 106
                              call $wat_line_fragment
                              drop
                            else
                              local.get $op
                              i32.const 12
                              i32.eq
                              if
                                local.get $indent
                                i32.const 107
                                call $wat_line_fragment
                                drop
                              else
                                local.get $op
                                i32.const 13
                                i32.eq
                                if
                                  local.get $indent
                                  i32.const 108
                                  call $wat_line_fragment
                                  drop
                                else
                                  local.get $op
                                  i32.const 14
                                  i32.eq
                                  if
                                    local.get $indent
                                    i32.const 109
                                    call $wat_line_fragment
                                    drop
                                  else
                                    local.get $op
                                    i32.const 15
                                    i32.eq
                                    if
                                      local.get $indent
                                      i32.const 110
                                      call $wat_line_fragment
                                      drop
                                    else
                                      local.get $op
                                      i32.const 16
                                      i32.eq
                                      if
                                        local.get $indent
                                        i32.const 111
                                        call $wat_line_fragment
                                        drop
                                      else
                                        local.get $op
                                        i32.const 17
                                        i32.eq
                                        if
                                          local.get $indent
                                          i32.const 112
                                          local.get $index
                                          i32.const 4
                                          i32.mul
                                          i32.const 467032
                                          i32.add
                                          i32.load
                                          call $wat_line_name
                                          drop
                                        else
                                          local.get $op
                                          i32.const 18
                                          i32.eq
                                          if
                                            local.get $indent
                                            i32.const 113
                                            call $wat_line_fragment
                                            drop
                                          else
                                            local.get $op
                                            i32.const 19
                                            i32.eq
                                            if
                                              local.get $indent
                                              i32.const 114
                                              call $wat_line_fragment
                                              drop
                                            else
                                              local.get $op
                                              i32.const 20
                                              i32.eq
                                              if
                                                local.get $indent
                                                i32.const 115
                                                call $wat_line_fragment
                                                drop
                                                local.get $indent
                                                i32.const 1
                                                i32.add
                                                local.set $indent
                                              else
                                                local.get $op
                                                i32.const 21
                                                i32.eq
                                                if
                                                  local.get $indent
                                                  i32.const 1
                                                  i32.sub
                                                  local.set $indent
                                                  local.get $indent
                                                  i32.const 116
                                                  call $wat_line_fragment
                                                  drop
                                                  local.get $indent
                                                  i32.const 1
                                                  i32.add
                                                  local.set $indent
                                                else
                                                  local.get $op
                                                  i32.const 22
                                                  i32.eq
                                                  if
                                                    local.get $indent
                                                    i32.const 1
                                                    i32.sub
                                                    local.set $indent
                                                    local.get $indent
                                                    i32.const 117
                                                    call $wat_line_fragment
                                                    drop
                                                  else
                                                    local.get $op
                                                    i32.const 23
                                                    i32.eq
                                                    if
                                                      local.get $indent
                                                      i32.const 118
                                                      local.get $index
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 335960
                                                      i32.add
                                                      i32.load
                                                      call $wat_line_number
                                                      drop
                                                      local.get $indent
                                                      i32.const 1
                                                      i32.add
                                                      local.set $indent
                                                      local.get $indent
                                                      i32.const 119
                                                      local.get $index
                                                      i32.const 4
                                                      i32.mul
                                                      i32.const 335960
                                                      i32.add
                                                      i32.load
                                                      call $wat_line_number
                                                      drop
                                                      local.get $indent
                                                      i32.const 1
                                                      i32.add
                                                      local.set $indent
                                                    else
                                                      local.get $op
                                                      i32.const 24
                                                      i32.eq
                                                      if
                                                        local.get $indent
                                                        i32.const 105
                                                        call $wat_line_fragment
                                                        drop
                                                        local.get $indent
                                                        i32.const 120
                                                        local.get $index
                                                        i32.const 4
                                                        i32.mul
                                                        i32.const 335960
                                                        i32.add
                                                        i32.load
                                                        call $wat_line_number
                                                        drop
                                                      else
                                                        local.get $op
                                                        i32.const 25
                                                        i32.eq
                                                        if
                                                          local.get $indent
                                                          i32.const 121
                                                          local.get $index
                                                          i32.const 4
                                                          i32.mul
                                                          i32.const 335960
                                                          i32.add
                                                          i32.load
                                                          call $wat_line_number
                                                          drop
                                                          local.get $indent
                                                          i32.const 1
                                                          i32.sub
                                                          local.set $indent
                                                          local.get $indent
                                                          i32.const 117
                                                          call $wat_line_fragment
                                                          drop
                                                          local.get $indent
                                                          i32.const 1
                                                          i32.sub
                                                          local.set $indent
                                                          local.get $indent
                                                          i32.const 117
                                                          call $wat_line_fragment
                                                          drop
                                                        else
                                                          local.get $op
                                                          i32.const 26
                                                          i32.eq
                                                          if
                                                            local.get $indent
                                                            i32.const 122
                                                            local.get $index
                                                            i32.const 4
                                                            i32.mul
                                                            i32.const 335960
                                                            i32.add
                                                            i32.load
                                                            call $wat_line_number
                                                            drop
                                                          else
                                                            local.get $op
                                                            i32.const 27
                                                            i32.eq
                                                            if
                                                              local.get $index
                                                              i32.const 4
                                                              i32.mul
                                                              i32.const 335960
                                                              i32.add
                                                              i32.load
                                                              local.set $global
                                                              local.get $indent
                                                              i32.const 96
                                                              local.get $global
                                                              i32.const 4
                                                              i32.mul
                                                              i32.const 535656
                                                              i32.add
                                                              i32.load
                                                              call $wat_line_number
                                                              drop
                                                              local.get $indent
                                                              i32.const 123
                                                              call $wat_line_fragment
                                                              drop
                                                            else
                                                              local.get $op
                                                              i32.const 28
                                                              i32.eq
                                                              if
                                                                local.get $index
                                                                i32.const 4
                                                                i32.mul
                                                                i32.const 335960
                                                                i32.add
                                                                i32.load
                                                                local.set $global
                                                                local.get $indent
                                                                i32.const 125
                                                                call $wat_line_fragment
                                                                drop
                                                                local.get $indent
                                                                i32.const 96
                                                                local.get $global
                                                                i32.const 4
                                                                i32.mul
                                                                i32.const 535656
                                                                i32.add
                                                                i32.load
                                                                call $wat_line_number
                                                                drop
                                                                local.get $indent
                                                                i32.const 128
                                                                call $wat_line_fragment
                                                                drop
                                                                local.get $indent
                                                                i32.const 124
                                                                call $wat_line_fragment
                                                                drop
                                                              else
                                                                local.get $op
                                                                i32.const 29
                                                                i32.eq
                                                                if
                                                                  local.get $index
                                                                  i32.const 4
                                                                  i32.mul
                                                                  i32.const 335960
                                                                  i32.add
                                                                  i32.load
                                                                  local.set $global
                                                                  local.get $indent
                                                                  i32.const 130
                                                                  call $wat_line_fragment
                                                                  drop
                                                                  local.get $indent
                                                                  i32.const 101
                                                                  call $wat_line_fragment
                                                                  drop
                                                                  local.get $indent
                                                                  i32.const 96
                                                                  local.get $global
                                                                  i32.const 4
                                                                  i32.mul
                                                                  i32.const 535656
                                                                  i32.add
                                                                  i32.load
                                                                  call $wat_line_number
                                                                  drop
                                                                  local.get $indent
                                                                  i32.const 99
                                                                  call $wat_line_fragment
                                                                  drop
                                                                  local.get $indent
                                                                  i32.const 123
                                                                  call $wat_line_fragment
                                                                  drop
                                                                else
                                                                  local.get $op
                                                                  i32.const 30
                                                                  i32.eq
                                                                  if
                                                                    local.get $index
                                                                    i32.const 4
                                                                    i32.mul
                                                                    i32.const 335960
                                                                    i32.add
                                                                    i32.load
                                                                    local.set $global
                                                                    local.get $indent
                                                                    i32.const 125
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 126
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 127
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 130
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 101
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 96
                                                                    local.get $global
                                                                    i32.const 4
                                                                    i32.mul
                                                                    i32.const 535656
                                                                    i32.add
                                                                    i32.load
                                                                    call $wat_line_number
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 99
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 128
                                                                    call $wat_line_fragment
                                                                    drop
                                                                    local.get $indent
                                                                    i32.const 124
                                                                    call $wat_line_fragment
                                                                    drop
                                                                  end
                                                                end
                                                              end
                                                            end
                                                          end
                                                        end
                                                      end
                                                    end
                                                  end
                                                end
                                              end
                                            end
                                          end
                                        end
                                      end
                                    end
                                  end
                                end
                              end
                            end
                          end
                        end
                      end
                    end
                  end
                end
              end
            end
          end
        end
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop224
      end
    end
    local.get $indent
    i32.const 96
    i32.const 0
    call $wat_line_number
    drop
    i32.const 1
    i32.const 129
    call $wat_line_fragment
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $emit_current_function (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    call $begin_outputs
    drop
    call $emit_win_function
    drop
    call $emit_host_function
    drop
    call $emit_wat_function
    drop
    i32.const 537488
    i32.load
    i32.const 1
    i32.add
    local.set $__tmp
    i32.const 537488
    local.get $__idx
    i32.store
    i32.const 533604
    i32.load
    call $is_main_name
    i32.const 0
    i32.ne
    if
      i32.const 1
      local.set $__tmp
      i32.const 537492
      local.get $__idx
      i32.store
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_primary (result i32)
    (local $name i32)
    (local $index i32)
    (local $argc i32)
    (local $global i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $name
    i32.const 0
    local.set $index
    i32.const 0
    local.set $argc
    i32.const 0
    local.set $global
    i32.const 16
    i32.load
    i32.const 257
    i32.eq
    if
      i32.const 1
      i32.const 20
      i32.load
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      call $advance_token
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 256
    i32.eq
    if
      i32.const 24
      i32.load
      local.set $name
      call $peek_token
      i32.const 40
      i32.eq
      if
        call $advance_token
        drop
        i32.const 40
        call $expect
        drop
        i32.const 0
        local.set $argc
        i32.const 16
        i32.load
        i32.const 41
        i32.ne
        if
          call $parse_expression
          drop
          i32.const 1
          local.set $argc
          block $break260
            loop $loop260
              i32.const 16
              i32.load
              i32.const 44
              i32.eq
              i32.eqz
              br_if $break260
              call $advance_token
              drop
              call $parse_expression
              drop
              local.get $argc
              i32.const 1
              i32.add
              local.set $argc
              local.get $argc
              i32.const 4
              i32.gt_s
              if
                i32.const 9401
                call $fail
                return
              end
              br $loop260
            end
          end
        end
        i32.const 41
        call $expect
        drop
        i32.const 17
        local.get $argc
        i32.const 0
        local.get $name
        call $emit_mir
        drop
        i32.const 0
        return
      end
      call $advance_token
      drop
      i32.const 16
      i32.load
      i32.const 91
      i32.eq
      if
        local.get $name
        call $find_global
        local.set $global
        local.get $global
        i32.const 0
        i32.lt_s
        if
          i32.const 9402
          call $fail
          return
        end
        call $advance_token
        drop
        call $parse_expression
        drop
        i32.const 93
        call $expect
        drop
        i32.const 29
        local.get $global
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
        i32.const 0
        return
      end
      local.get $name
      call $find_local
      local.set $index
      local.get $index
      i32.const 0
      i32.ge_s
      if
        i32.const 2
        local.get $index
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
        i32.const 0
        return
      end
      local.get $name
      call $find_global
      local.set $global
      local.get $global
      i32.const 0
      i32.lt_s
      if
        i32.const 9403
        call $fail
        return
      end
      local.get $global
      i32.const 4
      i32.mul
      i32.const 534632
      i32.add
      i32.load
      i32.const 1
      i32.ne
      if
        i32.const 9404
        call $fail
        return
      end
      i32.const 27
      local.get $global
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 40
    i32.eq
    if
      call $advance_token
      drop
      call $parse_expression
      drop
      i32.const 41
      call $expect
      drop
      i32.const 0
      return
    end
    i32.const 9405
    call $fail
    return
    i32.const 0
  )
  (func $parse_unary (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 16
    i32.load
    i32.const 45
    i32.eq
    if
      call $advance_token
      drop
      call $parse_unary
      drop
      i32.const 9
      i32.const 0
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 33
    i32.eq
    if
      call $advance_token
      drop
      call $parse_unary
      drop
      i32.const 10
      i32.const 0
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    call $parse_primary
    return
    i32.const 0
  )
  (func $parse_multiplicative (result i32)
    (local $op i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $op
    call $parse_unary
    drop
    block $break270
      loop $loop270
        i32.const 1
        i32.eqz
        br_if $break270
        i32.const 16
        i32.load
        local.set $op
        local.get $op
        i32.const 42
        i32.eq
        if
          call $advance_token
          drop
          call $parse_unary
          drop
          i32.const 6
          i32.const 0
          i32.const 0
          i32.const 0
          call $emit_mir
          drop
        else
          local.get $op
          i32.const 47
          i32.eq
          if
            call $advance_token
            drop
            call $parse_unary
            drop
            i32.const 7
            i32.const 0
            i32.const 0
            i32.const 0
            call $emit_mir
            drop
          else
            local.get $op
            i32.const 37
            i32.eq
            if
              call $advance_token
              drop
              call $parse_unary
              drop
              i32.const 8
              i32.const 0
              i32.const 0
              i32.const 0
              call $emit_mir
              drop
            else
              br $break270
            end
          end
        end
        br $loop270
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_additive (result i32)
    (local $op i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $op
    call $parse_multiplicative
    drop
    block $break274
      loop $loop274
        i32.const 1
        i32.eqz
        br_if $break274
        i32.const 16
        i32.load
        local.set $op
        local.get $op
        i32.const 43
        i32.eq
        if
          call $advance_token
          drop
          call $parse_multiplicative
          drop
          i32.const 4
          i32.const 0
          i32.const 0
          i32.const 0
          call $emit_mir
          drop
        else
          local.get $op
          i32.const 45
          i32.eq
          if
            call $advance_token
            drop
            call $parse_multiplicative
            drop
            i32.const 5
            i32.const 0
            i32.const 0
            i32.const 0
            call $emit_mir
            drop
          else
            br $break274
          end
        end
        br $loop274
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_relational (result i32)
    (local $op i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $op
    call $parse_additive
    drop
    block $break277
      loop $loop277
        i32.const 1
        i32.eqz
        br_if $break277
        i32.const 16
        i32.load
        local.set $op
        local.get $op
        i32.const 60
        i32.eq
        if
          call $advance_token
          drop
          call $parse_additive
          drop
          i32.const 13
          i32.const 0
          i32.const 0
          i32.const 0
          call $emit_mir
          drop
        else
          local.get $op
          i32.const 62
          i32.eq
          if
            call $advance_token
            drop
            call $parse_additive
            drop
            i32.const 15
            i32.const 0
            i32.const 0
            i32.const 0
            call $emit_mir
            drop
          else
            local.get $op
            i32.const 266
            i32.eq
            if
              call $advance_token
              drop
              call $parse_additive
              drop
              i32.const 14
              i32.const 0
              i32.const 0
              i32.const 0
              call $emit_mir
              drop
            else
              local.get $op
              i32.const 267
              i32.eq
              if
                call $advance_token
                drop
                call $parse_additive
                drop
                i32.const 16
                i32.const 0
                i32.const 0
                i32.const 0
                call $emit_mir
                drop
              else
                br $break277
              end
            end
          end
        end
        br $loop277
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_equality (result i32)
    (local $op i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $op
    call $parse_relational
    drop
    block $break282
      loop $loop282
        i32.const 1
        i32.eqz
        br_if $break282
        i32.const 16
        i32.load
        local.set $op
        local.get $op
        i32.const 264
        i32.eq
        if
          call $advance_token
          drop
          call $parse_relational
          drop
          i32.const 11
          i32.const 0
          i32.const 0
          i32.const 0
          call $emit_mir
          drop
        else
          local.get $op
          i32.const 265
          i32.eq
          if
            call $advance_token
            drop
            call $parse_relational
            drop
            i32.const 12
            i32.const 0
            i32.const 0
            i32.const 0
            call $emit_mir
            drop
          else
            br $break282
          end
        end
        br $loop282
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_expression (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    call $parse_equality
    return
    i32.const 0
  )
  (func $parse_block (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 123
    call $expect
    drop
    block $break285
      loop $loop285
        i32.const 16
        i32.load
        i32.const 125
        i32.ne
        i32.eqz
        br_if $break285
        i32.const 16
        i32.load
        i32.const 0
        i32.eq
        if
          i32.const 9501
          call $fail
          return
        end
        call $parse_statement
        drop
        i32.const 537496
        i32.load
        i32.const 0
        i32.ne
        if
          i32.const 1
          i32.const -1
          i32.mul
          return
        end
        br $loop285
      end
    end
    i32.const 125
    call $expect
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_statement (result i32)
    (local $name i32)
    (local $index i32)
    (local $global i32)
    (local $control i32)
    (local $begin i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $name
    i32.const 0
    local.set $index
    i32.const 0
    local.set $global
    i32.const 0
    local.set $control
    i32.const 0
    local.set $begin
    i32.const 16
    i32.load
    i32.const 259
    i32.eq
    if
      call $advance_token
      drop
      call $parse_expression
      drop
      i32.const 59
      call $expect
      drop
      i32.const 19
      i32.const 0
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 258
    i32.eq
    if
      call $advance_token
      drop
      i32.const 16
      i32.load
      i32.const 256
      i32.ne
      if
        i32.const 9502
        call $fail
        return
      end
      i32.const 24
      i32.load
      local.set $name
      call $advance_token
      drop
      local.get $name
      call $add_local
      local.set $index
      i32.const 16
      i32.load
      i32.const 61
      i32.eq
      if
        call $advance_token
        drop
        call $parse_expression
        drop
      else
        i32.const 1
        i32.const 0
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
      end
      i32.const 59
      call $expect
      drop
      i32.const 3
      local.get $index
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 260
    i32.eq
    if
      call $advance_token
      drop
      i32.const 40
      call $expect
      drop
      call $parse_expression
      drop
      i32.const 41
      call $expect
      drop
      call $new_control
      local.set $control
      i32.const 20
      local.get $control
      i32.const 0
      i32.const 0
      call $emit_mir
      local.set $begin
      call $parse_statement
      drop
      i32.const 16
      i32.load
      i32.const 261
      i32.eq
      if
        local.get $begin
        i32.const 1
        call $patch_mir_b
        drop
        i32.const 21
        local.get $control
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
        call $advance_token
        drop
        call $parse_statement
        drop
        i32.const 22
        local.get $control
        i32.const 1
        i32.const 0
        call $emit_mir
        drop
      else
        i32.const 22
        local.get $control
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
      end
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 262
    i32.eq
    if
      call $advance_token
      drop
      call $new_control
      local.set $control
      i32.const 23
      local.get $control
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 40
      call $expect
      drop
      call $parse_expression
      drop
      i32.const 41
      call $expect
      drop
      i32.const 24
      local.get $control
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 537480
      i32.load
      i32.const 64
      i32.ge_s
      if
        i32.const 9503
        call $fail
        return
      end
      i32.const 537480
      i32.load
      local.get $control
      local.set $__tmp
      local.set $__idx
      local.get $__tmp
      i32.const 4
      i32.mul
      i32.const 537224
      i32.add
      local.get $__idx
      i32.store
      i32.const 537480
      i32.load
      i32.const 1
      i32.add
      local.set $__tmp
      i32.const 537480
      local.get $__idx
      i32.store
      call $parse_statement
      drop
      i32.const 537480
      i32.load
      i32.const 1
      i32.sub
      local.set $__tmp
      i32.const 537480
      local.get $__idx
      i32.store
      i32.const 25
      local.get $control
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 263
    i32.eq
    if
      i32.const 537480
      i32.load
      i32.const 0
      i32.le_s
      if
        i32.const 9504
        call $fail
        return
      end
      call $advance_token
      drop
      i32.const 59
      call $expect
      drop
      i32.const 26
      i32.const 537480
      i32.load
      i32.const 1
      i32.sub
      i32.const 4
      i32.mul
      i32.const 537224
      i32.add
      i32.load
      i32.const 0
      i32.const 0
      call $emit_mir
      drop
      i32.const 0
      return
    end
    i32.const 16
    i32.load
    i32.const 123
    i32.eq
    if
      call $parse_block
      return
    end
    i32.const 16
    i32.load
    i32.const 256
    i32.eq
    if
      i32.const 24
      i32.load
      local.set $name
      call $peek_token
      i32.const 61
      i32.eq
      if
        call $advance_token
        drop
        i32.const 61
        call $expect
        drop
        call $parse_expression
        drop
        i32.const 59
        call $expect
        drop
        local.get $name
        call $find_local
        local.set $index
        local.get $index
        i32.const 0
        i32.ge_s
        if
          i32.const 3
          local.get $index
          i32.const 0
          i32.const 0
          call $emit_mir
          drop
          i32.const 0
          return
        end
        local.get $name
        call $find_global
        local.set $global
        local.get $global
        i32.const 0
        i32.lt_s
        if
          i32.const 9505
          call $fail
          return
        end
        local.get $global
        i32.const 4
        i32.mul
        i32.const 534632
        i32.add
        i32.load
        i32.const 1
        i32.ne
        if
          i32.const 9506
          call $fail
          return
        end
        i32.const 28
        local.get $global
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
        i32.const 0
        return
      end
      call $peek_token
      i32.const 91
      i32.eq
      if
        call $advance_token
        drop
        i32.const 91
        call $expect
        drop
        local.get $name
        call $find_global
        local.set $global
        local.get $global
        i32.const 0
        i32.lt_s
        if
          i32.const 9507
          call $fail
          return
        end
        call $parse_expression
        drop
        i32.const 93
        call $expect
        drop
        i32.const 61
        call $expect
        drop
        call $parse_expression
        drop
        i32.const 59
        call $expect
        drop
        i32.const 30
        local.get $global
        i32.const 0
        i32.const 0
        call $emit_mir
        drop
        i32.const 0
        return
      end
    end
    call $parse_expression
    drop
    i32.const 59
    call $expect
    drop
    i32.const 18
    i32.const 0
    i32.const 0
    i32.const 0
    call $emit_mir
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_parameter_list (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $__tmp
    i32.const 537220
    local.get $__idx
    i32.store
    i32.const 40
    call $expect
    drop
    i32.const 16
    i32.load
    i32.const 41
    i32.ne
    if
      block $break307
        loop $loop307
          i32.const 1
          i32.eqz
          br_if $break307
          i32.const 258
          call $expect
          drop
          i32.const 16
          i32.load
          i32.const 256
          i32.ne
          if
            i32.const 9601
            call $fail
            return
          end
          i32.const 537220
          i32.load
          i32.const 4
          i32.ge_s
          if
            i32.const 9602
            call $fail
            return
          end
          i32.const 537220
          i32.load
          i32.const 24
          i32.load
          local.set $__tmp
          local.set $__idx
          local.get $__tmp
          i32.const 4
          i32.mul
          i32.const 537204
          i32.add
          local.get $__idx
          i32.store
          i32.const 537220
          i32.load
          i32.const 1
          i32.add
          local.set $__tmp
          i32.const 537220
          local.get $__idx
          i32.store
          call $advance_token
          drop
          i32.const 16
          i32.load
          i32.const 44
          i32.ne
          if
            br $break307
          end
          call $advance_token
          drop
          br $loop307
        end
      end
    end
    i32.const 41
    call $expect
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $begin_function (param $name i32) (result i32)
    (local $index i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $index
    local.get $name
    local.set $__tmp
    i32.const 533604
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 532568
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 533596
    local.get $__idx
    i32.store
    i32.const 537220
    i32.load
    local.set $__tmp
    i32.const 533600
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537480
    local.get $__idx
    i32.store
    i32.const 0
    local.set $index
    block $break311
      loop $loop311
        local.get $index
        i32.const 537220
        i32.load
        i32.lt_s
        i32.eqz
        br_if $break311
        local.get $index
        i32.const 4
        i32.mul
        i32.const 537204
        i32.add
        i32.load
        call $add_local
        drop
        local.get $index
        i32.const 1
        i32.add
        local.set $index
        br $loop311
      end
    end
    i32.const 0
    return
    i32.const 0
  )
  (func $parse_top_level (result i32)
    (local $name i32)
    (local $size i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $name
    i32.const 0
    local.set $size
    i32.const 258
    call $expect
    drop
    i32.const 16
    i32.load
    i32.const 256
    i32.ne
    if
      i32.const 9701
      call $fail
      return
    end
    i32.const 24
    i32.load
    local.set $name
    call $advance_token
    drop
    i32.const 16
    i32.load
    i32.const 40
    i32.eq
    if
      call $parse_parameter_list
      drop
      i32.const 16
      i32.load
      i32.const 59
      i32.eq
      if
        local.get $name
        i32.const 537220
        i32.load
        call $add_extern
        drop
        call $advance_token
        drop
        i32.const 0
        return
      end
      local.get $name
      call $begin_function
      drop
      call $parse_block
      drop
      call $emit_current_function
      drop
      i32.const 0
      return
    end
    i32.const 1
    local.set $size
    i32.const 16
    i32.load
    i32.const 91
    i32.eq
    if
      call $advance_token
      drop
      i32.const 16
      i32.load
      i32.const 257
      i32.ne
      if
        i32.const 9702
        call $fail
        return
      end
      i32.const 20
      i32.load
      local.set $size
      call $advance_token
      drop
      i32.const 93
      call $expect
      drop
    end
    i32.const 59
    call $expect
    drop
    local.get $name
    local.get $size
    call $add_global
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $finish_outputs (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 537492
    i32.load
    i32.const 0
    i32.eq
    if
      i32.const 9801
      call $fail
      drop
    end
    i32.const 537500
    i32.load
    i32.const 0
    i32.eq
    if
      call $begin_outputs
      drop
    end
    i32.const 3
    i32.const 129
    call $output_fragment
    drop
    i32.const 3
    call $output_newline
    drop
    i32.const 537496
    i32.load
    call $uxp_finish
    return
    i32.const 0
  )
  (func $initialize_compiler (result i32)
    (local $__tmp i32)
    (local $__idx i32)
    call $uxp_source_len
    local.set $__tmp
    i32.const 0
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 4
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 8
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 12
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 16
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 20
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 24
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 28
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 32
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 36
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 270416
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 270420
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 532568
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 533596
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 533600
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 536680
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 536684
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537200
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537480
    local.get $__idx
    i32.store
    i32.const 1
    local.set $__tmp
    i32.const 537484
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537488
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537492
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537496
    local.get $__idx
    i32.store
    i32.const 0
    local.set $__tmp
    i32.const 537500
    local.get $__idx
    i32.store
    call $advance_token
    drop
    i32.const 0
    return
    i32.const 0
  )
  (func $main (export "main") (result i32)
    (local $rc i32)
    (local $__tmp i32)
    (local $__idx i32)
    i32.const 0
    local.set $rc
    call $uxp_init
    local.set $rc
    local.get $rc
    i32.const 0
    i32.ne
    if
      local.get $rc
      return
    end
    call $initialize_compiler
    drop
    block $break320
      loop $loop320
        i32.const 16
        i32.load
        i32.const 0
        i32.ne
        i32.eqz
        br_if $break320
        i32.const 16
        i32.load
        i32.const 258
        i32.ne
        if
          i32.const 9901
          call $fail
          drop
          br $break320
        end
        call $parse_top_level
        drop
        i32.const 537496
        i32.load
        i32.const 0
        i32.ne
        if
          br $break320
        end
        br $loop320
      end
    end
    call $finish_outputs
    return
    i32.const 0
  )
)
