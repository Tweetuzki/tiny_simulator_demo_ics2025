import re
from typing import Optional, Dict, Any


class Operand:
    """x86-64 操作数解析器 - 简化版本"""

    def __init__(self, operand_str: str):
        self.original_str = operand_str.strip()
        self.type = None
        self.form = None
        self.base_reg = None
        self.index_reg = None
        self.scale = 1
        self.displacement = "0"
        self.immediate_value = None

        self._parse_operand()

    def _parse_operand(self):
        """解析操作字符串"""
        operand = self.original_str

        # 1. 立即数 $Imm
        if operand.startswith('$'):
            self.type = 'Immediate'
            self.form = '$Imm'
            self.immediate_value = operand[1:]
            return

        # 2. 寄存器 %reg
        if operand.startswith('%') and '(' not in operand:
            self.type = 'Register'
            self.form = 'r_a'
            self.base_reg = operand
            return

        # 3. 内存操作数
        self.type = 'Memory'
        self._parse_memory_operand(operand)

    def _parse_memory_operand(self, operand: str):
        """解析内存操作数"""

        # 定义各种内存寻址模式的正则表达式
        patterns = [
            # Imm(r_b, r_i, s)
            (r'^(\w+)\(%(\w+),%(\w+),([1248])\)$', 'Imm(r_b, r_i, s)'),
            # (r_b, r_i, s)
            (r'^\(%(\w+),%(\w+),([1248])\)$', '(r_b, r_i, s)'),
            # Imm(, r_i, s)
            (r'^(\w+)\(,%(\w+),([1248])\)$', 'Imm(, r_i, s)'),
            # (, r_i, s)
            (r'^\(,%(\w+),([1248])\)$', '(, r_i, s)'),
            # Imm(r_b, r_i)
            (r'^(\w+)\(%(\w+),%(\w+)\)$', 'Imm(r_b, r_i)'),
            # (r_b, r_i)
            (r'^\(%(\w+),%(\w+)\)$', '(r_b, r_i)'),
            # Imm(r_b)
            (r'^(\w+)\(%(\w+)\)$', 'Imm(r_b)'),
            # (r_b)
            (r'^\(%(\w+)\)$', '(r_a)'),
            # Imm
            (r'^(\w+)$', 'Imm')
        ]

        for pattern, form in patterns:
            match = re.match(pattern, operand)
            if match:
                self.form = form
                groups = match.groups()

                if form == 'Imm(r_b, r_i, s)':
                    self.displacement = groups[0]
                    self.base_reg = f"%{groups[1]}"
                    self.index_reg = f"%{groups[2]}"
                    self.scale = int(groups[3])
                elif form == '(r_b, r_i, s)':
                    self.base_reg = f"%{groups[0]}"
                    self.index_reg = f"%{groups[1]}"
                    self.scale = int(groups[2])
                elif form == 'Imm(, r_i, s)':
                    self.displacement = groups[0]
                    self.index_reg = f"%{groups[1]}"
                    self.scale = int(groups[2])
                elif form == '(, r_i, s)':
                    self.index_reg = f"%{groups[0]}"
                    self.scale = int(groups[1])
                elif form == 'Imm(r_b, r_i)':
                    self.displacement = groups[0]
                    self.base_reg = f"%{groups[1]}"
                    self.index_reg = f"%{groups[2]}"
                elif form == '(r_b, r_i)':
                    self.base_reg = f"%{groups[0]}"
                    self.index_reg = f"%{groups[1]}"
                elif form == 'Imm(r_b)':
                    self.displacement = groups[0]
                    self.base_reg = f"%{groups[1]}"
                elif form == '(r_a)':
                    self.base_reg = f"%{groups[0]}"
                elif form == 'Imm':
                    self.displacement = groups[0]

                return

        # 如果没有匹配任何模式，设为未知格式
        self.form = 'Unknown'

    def get_operand_value(self) -> str:
        """返回操作数值表达式"""
        if self.type == 'Immediate':
            return f"Imm = {self.immediate_value}"
        elif self.type == 'Register':
            return f"R[{self.base_reg}]"
        elif self.type == 'Memory':
            if self.form == 'Imm':
                return f"M[{self.displacement}]"
            elif self.form == '(r_a)':
                return f"M[R[{self.base_reg}]]"
            elif self.form == 'Imm(r_b)':
                return f"M[{self.displacement} + R[{self.base_reg}]]"
            elif self.form == '(r_b, r_i)':
                return f"M[R[{self.base_reg}] + R[{self.index_reg}]]"
            elif self.form == 'Imm(r_b, r_i)':
                return f"M[{self.displacement} + R[{self.base_reg}] + R[{self.index_reg}]]"
            elif self.form == '(, r_i, s)':
                return f"M[R[{self.index_reg}] * {self.scale}]"
            elif self.form == 'Imm(, r_i, s)':
                return f"M[{self.displacement} + R[{self.index_reg}] * {self.scale}]"
            elif self.form == '(r_b, r_i, s)':
                return f"M[R[{self.base_reg}] + R[{self.index_reg}] * {self.scale}]"
            elif self.form == 'Imm(r_b, r_i, s)':
                return f"M[{self.displacement} + R[{self.base_reg}] + R[{self.index_reg}] * {self.scale}]"

        return "Unknown"

    def __str__(self) -> str:
        """返回操作数的字符串表示"""
        result = f"Operand: {self.original_str}\n"
        result += f"Type: {self.type}\n"
        result += f"Form: {self.form}\n"

        if self.base_reg:
            result += f"Base register: {self.base_reg}\n"
        if self.index_reg:
            result += f"Index register: {self.index_reg}\n"
        if self.scale != 1:
            result += f"Scale: {self.scale}\n"
        if self.displacement != "0":
            result += f"Displacement: {self.displacement}\n"
        if self.immediate_value:
            result += f"Immediate value: {self.immediate_value}\n"

        result += f"Value: {self.get_operand_value()}"
        return result

    def to_dict(self) -> Dict[str, Any]:
        """返回操作数的字典表示"""
        return {
            'original': self.original_str,
            'type': self.type,
            'form': self.form,
            'base_reg': self.base_reg,
            'index_reg': self.index_reg,
            'scale': self.scale,
            'displacement': self.displacement,
            'immediate_value': self.immediate_value,
            'value_expression': self.get_operand_value()
        }


def test_operand_parser():
    """测试操作数解析器"""
    test_cases = [
        '$42',  # Immediate
        '%rax',  # Register
        '0x1000',  # Memory absolute
        '(%rax)',  # Memory indirect
        '8(%rbx)',  # Base + displacement
        '(%rax,%rbx)',  # Indexed
        '16(%rax,%rbx)',  # Indexed with displacement
        '(,%rcx,4)',  # Scaled indexed
        '32(,%rcx,4)',  # Scaled indexed with displacement
        '(%rax,%rcx,4)',  # Scaled indexed with base
        '64(%rax,%rcx,8)'  # Scaled indexed with base and displacement
    ]

    print("x86-64 Operand Parser Test Results:")
    print("=" * 50)

    for case in test_cases:
        print(f"\nParsing: {case}")
        operand = Operand(case)
        print(operand)
        print("-" * 30)


if __name__ == "__main__":
    test_operand_parser()