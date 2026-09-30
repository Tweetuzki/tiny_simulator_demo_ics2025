"""virtual_machine.py 的功能测试。

覆盖所有 `_execute_*` 函数：算术运算、位运算、比较、数据传送、条件跳转、栈与子程序。

两种运行方式（都在仓库根目录下执行）：

    python3 test/test_virtual_machine.py                # 只用标准库，无需安装任何依赖
    python3 -m pytest test/test_virtual_machine.py -v   # 用 pytest 也可以（uv run --with pytest ...）

每个 `test_*` 函数是一组断言，出错会打印实际值与期望值。
"""

import contextlib
import io
import sys
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from virtual_machine import VirtualMachine

HERE = Path(__file__).resolve().parent
MEM_SIZE = 1024


def run_asm(source: str) -> VirtualMachine:
    """把一段汇编源码写进临时文件后执行，返回执行完的虚拟机。"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "program.txt"
        path.write_text(source.strip() + "\n")
        vm = VirtualMachine(MEM_SIZE)
        vm.load(str(path))
        vm.execute()
        return vm


def run_file(name: str) -> VirtualMachine:
    """执行 test/ 目录下已有的用例文件。"""
    vm = VirtualMachine(MEM_SIZE)
    vm.load(str(HERE / name))
    vm.execute()
    return vm


def assert_regs(vm: VirtualMachine, expected: dict):
    """检查若干寄存器的值。"""
    actual = {name: vm.reg.get_reg(name) for name in expected}
    assert actual == expected, f"寄存器应为 {expected}，实际为 {actual}"


def assert_flags(vm: VirtualMachine, cf=False, of=False, sf=False, zf=False):
    """检查标志寄存器（依次为 cf / of / sf / zf）。"""
    actual = (vm.reg.get_flag("cf"), vm.reg.get_flag("of"),
              vm.reg.get_flag("sf"), vm.reg.get_flag("zf"))
    assert actual == (cf, of, sf, zf), \
        f"标志位应为 cf={cf} of={of} sf={sf} zf={zf}，实际为 cf={actual[0]} of={actual[1]} sf={actual[2]} zf={actual[3]}"


# ---------------------------------------------------------------------------
# test/ 目录下已有的用例文件
# ---------------------------------------------------------------------------

def test_file_a_plus_b():
    vm = run_file("a_plus_b.txt")
    assert_regs(vm, {"rax": 7 + 11, "rbx": 11})
    assert_flags(vm)


def test_file_recur_sum():
    vm = run_file("recur_sum.txt")
    assert_regs(vm, {"rax": 36, "rcx": 36, "rdi": 0})   # 8 + 7 + ... + 1 = 36
    assert_flags(vm, zf=True)                           # 循环结束时 test 的结果为 0


def test_file_fib_array():
    vm = run_file("fib_array.txt")
    assert_regs(vm, {"rdx": 8, "rdi": 8, "rcx": 34})    # rcx = fib(9)
    values = [vm.memory.get_uint64(16 + 8 * i) for i in range(10)]
    assert values == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34], f"内存中的斐波那契数列为 {values}"


# ---------------------------------------------------------------------------
# 算术运算：add / sub
# ---------------------------------------------------------------------------

def test_add():
    vm = run_asm("""
        mov $7, %rax
        mov $11, %rbx
        add %rbx, %rax
    """)
    assert_regs(vm, {"rax": 18, "rbx": 11})     # 结果写回第二个操作数
    assert_flags(vm)


def test_add_writes_memory():
    vm = run_asm("""
        mov $5, %rax
        add %rax, 16
        mov 16, %rbx
    """)
    assert vm.memory.get_uint64(16) == 5
    assert_regs(vm, {"rbx": 5})


def test_add_flags():
    vm = run_asm("""
        mov $0, %rax
        add $0, %rax
    """)
    assert_flags(vm, zf=True)                   # 结果为 0

    vm = run_asm("""
        mov $9223372036854775807, %rax
        add $1, %rax
    """)
    assert_regs(vm, {"rax": 0x8000000000000000})
    assert_flags(vm, of=True, sf=True)          # 有符号溢出、结果为负


def test_sub():
    vm = run_asm("""
        mov $10, %rax
        sub $3, %rax
    """)
    assert_regs(vm, {"rax": 7})                 # AT&T 顺序：rax = rax - 3
    assert_flags(vm)


def test_sub_flags():
    vm = run_asm("""
        mov $3, %rax
        sub $10, %rax
    """)
    assert_regs(vm, {"rax": (3 - 10) & 0xFFFFFFFFFFFFFFFF})
    assert_flags(vm, cf=True, sf=True)          # 需要借位、结果为负


# ---------------------------------------------------------------------------
# 位运算：and / or / xor / test
# ---------------------------------------------------------------------------

def test_and():
    vm = run_asm("""
        mov $240, %rax
        mov $15, %rbx
        and %rbx, %rax
    """)
    assert_regs(vm, {"rax": 240 & 15, "rbx": 15})
    assert_flags(vm, zf=True)                   # 结果为 0；and 还会清零 cf / of


def test_or():
    vm = run_asm("""
        mov $255, %rax
        mov $9223372036854775808, %rbx
        or %rbx, %rax
    """)
    assert_regs(vm, {"rax": 0x80000000000000FF, "rbx": 0x8000000000000000})
    assert_flags(vm, sf=True)                   # 结果最高位为 1


def test_xor():
    vm = run_asm("""
        mov $255, %rax
        xor $255, %rax
    """)
    assert_regs(vm, {"rax": 0})
    assert_flags(vm, zf=True)


def test_test_does_not_write_back():
    vm = run_asm("""
        mov $12, %rax
        mov $12, %rbx
        test %rax, %rbx
    """)
    assert_regs(vm, {"rax": 12, "rbx": 12})     # test 只更新标志位
    assert_flags(vm)

    vm = run_asm("""
        mov $12, %rax
        test $0, %rax
    """)
    assert_regs(vm, {"rax": 12})
    assert_flags(vm, zf=True)


# ---------------------------------------------------------------------------
# 比较：cmp
# ---------------------------------------------------------------------------

def test_cmp_does_not_write_back():
    vm = run_asm("""
        mov $5, %rax
        mov $5, %rbx
        cmp %rbx, %rax
    """)
    assert_regs(vm, {"rax": 5, "rbx": 5})       # cmp 只更新标志位
    assert_flags(vm, zf=True)


def test_cmp_is_destination_minus_source():
    vm = run_asm("""
        mov $3, %rax
        mov $5, %rbx
        cmp %rbx, %rax
    """)
    assert_flags(vm, cf=True, sf=True)          # rax - rbx = -2：借位且为负

    vm = run_asm("""
        mov $5, %rax
        mov $3, %rbx
        cmp %rbx, %rax
    """)
    assert_flags(vm)                            # rax - rbx = 2


# ---------------------------------------------------------------------------
# 数据传送：mov（含各种内存寻址形式）
# ---------------------------------------------------------------------------

def test_mov():
    vm = run_asm("""
        mov $42, %rax
        mov %rax, %rbx
        mov %rbx, 16
        mov 16, %rcx
    """)
    assert_regs(vm, {"rax": 42, "rbx": 42, "rcx": 42})
    assert vm.memory.get_uint64(16) == 42


MEMORY_FORMS = [
    # (操作数写法, 期望地址)，其中 %r9 = 64、%r8 = 3
    ("16", 16),                 # Imm
    ("(%r9)", 64),              # (r_b)
    ("8(%r9)", 72),             # Imm(r_b)
    ("(%r9,%r8)", 67),          # (r_b, r_i)
    ("8(%r9,%r8)", 75),         # Imm(r_b, r_i)
    ("(%r9,%r8,4)", 76),        # (r_b, r_i, s)
    ("16(%r9,%r8,2)", 86),      # Imm(r_b, r_i, s)
    ("8(,%r8,2)", 14),          # Imm(, r_i, s)
    ("(,%r8,2)", 6),            # (, r_i, s)
]


def test_mov_memory_forms():
    """每种寻址方式都写一个值进去再读回来。"""
    for value, (operand, address) in enumerate(MEMORY_FORMS, start=101):
        vm = run_asm(f"""
            mov $64, %r9
            mov $3, %r8
            mov ${value}, {operand}
            mov {operand}, %rbx
        """)
        assert vm.memory.get_uint64(address) == value, f"写 {operand}（地址 {address}）后内存不对"
        assert_regs(vm, {"rbx": value})


# ---------------------------------------------------------------------------
# 跳转：jmp / je / jne / jl / jle / jge / jg
# ---------------------------------------------------------------------------

def jump_program(setup: list[str], jcc: str) -> str:
    """生成一个程序：条件满足就跳到最后的 `mov $1, %rbx`，否则 rbx = 0。"""
    n = len(setup)
    return "\n".join(setup + [f"{jcc} ${n + 3}", "mov $0, %rbx", f"jmp ${n + 4}", "mov $1, %rbx"])


JUMP_CASES = [
    # (指令, 前置指令, 是否应该跳转)
    ("je", ["mov $5, %rax", "cmp $5, %rax"], True),     # 相等
    ("je", ["mov $5, %rax", "cmp $6, %rax"], False),
    ("jne", ["mov $5, %rax", "cmp $6, %rax"], True),    # 不等
    ("jne", ["mov $5, %rax", "cmp $5, %rax"], False),
    ("jl", ["mov $5, %rax", "cmp $10, %rax"], True),    # 小于
    ("jl", ["mov $10, %rax", "cmp $5, %rax"], False),
    ("jle", ["mov $5, %rax", "cmp $5, %rax"], True),    # 小于等于
    ("jle", ["mov $10, %rax", "cmp $5, %rax"], False),
    ("jge", ["mov $5, %rax", "cmp $5, %rax"], True),    # 大于等于
    ("jge", ["mov $5, %rax", "cmp $10, %rax"], False),
    ("jg", ["mov $10, %rax", "cmp $5, %rax"], True),    # 大于
    ("jg", ["mov $5, %rax", "cmp $5, %rax"], False),
]


def test_jmp_forward():
    vm = run_asm("""
        mov $0, %rax
        jmp $3
        mov $1, %rax
        mov $2, %rbx
    """)
    assert_regs(vm, {"rax": 0, "rbx": 2})       # 第二条指令被跳过


def test_jmp_backward_loop():
    vm = run_asm("""
        mov $0, %rax
        add $1, %rax
        cmp $5, %rax
        jl $1
    """)
    assert_regs(vm, {"rax": 5})                 # 循环 5 次后退出


def test_conditional_jumps():
    for jcc, setup, taken in JUMP_CASES:
        vm = run_asm(jump_program(setup, jcc))
        expected = 1 if taken else 0
        assert vm.reg.get_reg("rbx") == expected, \
            f"{jcc} 在 {setup} 下应{'跳转' if taken else '不跳转'}"


def test_conditional_jumps_are_signed():
    # 0 - 1 = -1：有符号比较下 -1 < 1（sf != of），无符号比较则会得出相反结论
    vm = run_asm(jump_program(["mov $0, %rax", "sub $1, %rax", "cmp $1, %rax"], "jl"))
    assert_regs(vm, {"rax": 0xFFFFFFFFFFFFFFFF, "rbx": 1})

    vm = run_asm(jump_program(["mov $0, %rax", "sub $1, %rax", "cmp $1, %rax"], "jg"))
    assert_regs(vm, {"rbx": 0})


# ---------------------------------------------------------------------------
# 栈与子程序：push / pop / call / ret
# ---------------------------------------------------------------------------

def test_push():
    vm = run_asm("""
        mov $1234, %rax
        push %rax
        mov $0, %rbx
    """)
    assert_regs(vm, {"rax": 1234, "rsp": MEM_SIZE - 8})
    assert vm.memory.get_uint64(MEM_SIZE - 8) == 1234


def test_push_pop():
    vm = run_asm("""
        push $111
        push $222
        pop %rax
        pop %rbx
    """)
    assert_regs(vm, {"rax": 222, "rbx": 111})   # 后进先出
    assert_regs(vm, {"rsp": MEM_SIZE})          # 栈指针复原


def test_pop_reads_from_rsp():
    vm = run_asm(f"""
        mov $77, {MEM_SIZE - 8}
        mov ${MEM_SIZE - 8}, %rsp
        pop %rax
    """)
    assert_regs(vm, {"rax": 77, "rsp": MEM_SIZE})


def test_call_pushes_return_address():
    vm = run_asm("""
        call $3
        jmp $4
        mov $0, %rbx
        ret
    """)
    # call 压入的是下一条指令的地址（下标 1），ret 会跳回去
    assert vm.memory.get_uint64(MEM_SIZE - 8) == 1
    assert_regs(vm, {"rsp": MEM_SIZE, "rbx": 0})


def test_call_and_ret():
    # main 调用 sub1，sub1 再调用 sub2，逐层返回后栈指针复原
    vm = run_asm("""
        call $3
        mov $1, %rbx
        jmp $9
        mov $10, %rcx
        call $7
        mov $11, %rdx
        ret
        mov $12, %rsi
        ret
    """)
    assert_regs(vm, {"rcx": 10, "rsi": 12, "rdx": 11, "rbx": 1, "rsp": MEM_SIZE})


# ---------------------------------------------------------------------------
# 调试输出
# ---------------------------------------------------------------------------

def test_print_debug():
    vm = run_asm("mov $1, %rax")
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        vm.print_debug()
    output = buffer.getvalue()
    assert "Registers:" in output
    assert "rax:" in output
    assert "Memory:" in output


def main():
    tests = [value for name, value in sorted(globals().items())
             if name.startswith("test_") and callable(value)]
    failed = []
    for test in tests:
        try:
            test()
        except Exception:
            failed.append(test.__name__)
            print(f"FAIL {test.__name__}")
            traceback.print_exc()
        else:
            print(f"PASS {test.__name__}")
    print(f"\n{len(tests) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
