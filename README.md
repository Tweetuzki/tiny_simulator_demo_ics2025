# Tiny Simulator

Tiny simulator for toy-x86 code.

## Architecture

- `memory.py`：寄存器和内存；
- `arithmetic_logic_unit.py`：ALU，可设置标志寄存器；
- `inst_fetcher.py`：存储代码段；
- `decoder.py`：用于元操作数存取逻辑；
- `virtual_machine.py`：主要代码，Executor；
- `operand.py`：解析指令。

```plain
Fetch -> Decode (Ope->int) -> ALU -> Mem / Write-back(int -> Ope)
```

## Usage

示例：

```bash
python main.py -f test/a_plus_b.txt
```

将会输出：

```plain
Registers:
%rax:   0x12    0x00    0x00    ...
%rbx:   0x0B    0x00    0x00    ...
...
```

## Task

补全 `virtual_machine.py` 中 `_execute_xxx` 函数内 `raise NotImplementedError()` 的部分。

例：比如 `_execute_add(self, op1, op2)` 应补全为

```python
def _execute_add(self, ope1, ope2):
    val_a = self.decoder.read(ope1)
    val_b = self.decoder.read(ope2)
    val_e = self.alu.add(val_a, val_b)
    self.decoder.write(ope2, val_e)
```

## Testing

实现完成后，可用 `test/test_virtual_machine.py` 验证功能是否正确：

```bash
python3 test/test_virtual_machine.py   # 只用标准库，无需安装依赖
uv run pytest                          # 或者用 pytest（已作为 dev 依赖写在 pyproject.toml）
```

这些用例覆盖了所有 `_execute_xxx` 的功能（算术/位运算与标志位、各种内存寻址、条件跳转、栈与子程序），全部通过即说明实现无误。

## Limitations

- 支持的操作种类有限
- 不支持标记等功能
- 操作数 parser 可能有 bug
- 其他地方也可能有 bug
