from enum import Enum
from typing import List

from operand import Operand
from memory import Register


class InstFetcher:
    def __init__(self, reg_ctx: Register):
        self._inst = []
        self._reg_ctx = reg_ctx

    def load_instructions(self, file: str):
        with open(file, "r") as f:
            for line in f:
                self._inst.append(Instruction.from_str(line))

    def fetch(self) -> Instruction:
        rip = self._reg_ctx.get_reg("rip")
        self._reg_ctx.set_reg("rip", rip+1)
        if rip >= len(self._inst):
            raise EOFError("End of Instruction")
        return self._inst[rip]


class Instruction:
    def __init__(self):
        self._inst_type = None
        self._ope1 = None
        self._ope2 = None

    def get_inst_type(self):
        return self._inst_type

    def get_ope1(self):
        return self._ope1

    def get_ope2(self):
        return self._ope2

    @classmethod
    def _split_operands(cls, operands_str: str) -> List[str]:
        operands = []
        current = []
        paren_depth = 0

        for char in operands_str:
            if char == '(':
                paren_depth += 1
            elif char == ')':
                paren_depth -= 1

            if char == ',' and paren_depth == 0:
                operands.append(''.join(current).strip())
                current = []
            else:
                current.append(char)

        if current:
            operands.append(''.join(current).strip())

        return operands

    @classmethod
    def from_str(cls, inst: str):
        inst = inst.strip()

        parts = inst.split(None, 1)
        if not parts:
            raise ValueError("Empty instruction string")

        try:
            inst_type = InstType(parts[0].lower())
        except ValueError:
            raise ValueError(f"Unknown instruction type: {parts[0]}")

        ope1, ope2 = None, None

        if len(parts) > 1:
            operands_str = parts[1]
            operands = cls._split_operands(operands_str)

            match inst_type:
                case InstType.ADD | InstType.SUB | InstType.AND | InstType.OR | InstType.XOR | InstType.CMP | InstType.TEST | InstType.MOV:
                    if len(operands) != 2:
                        raise ValueError(
                            f"Instruction {inst_type.value} requires 2 operands, got {len(operands)}: {operands}")
                    ope1 = Operand(operands[0])
                    ope2 = Operand(operands[1])

                case InstType.CALL | InstType.JMP | InstType.JE | InstType.JNE | InstType.JLE | InstType.JL | InstType.JGE | InstType.JG | InstType.PUSH | InstType.POP:
                    if len(operands) != 1:
                        raise ValueError(
                            f"Instruction {inst_type.value} requires 1 operand, got {len(operands)}: {operands}")
                    ope1 = Operand(operands[0])

                case InstType.RET:
                    if len(operands) > 0:
                        raise ValueError(f"Instruction {inst_type.value} takes no operands")

        else:
            match inst_type:
                case InstType.RET:
                    pass
                case _:
                    if inst_type in [InstType.ADD, InstType.SUB, InstType.AND, InstType.OR, InstType.XOR,
                                     InstType.CMP, InstType.TEST, InstType.MOV]:
                        raise ValueError(f"Instruction {inst_type.value} requires 2 operands")
                    elif inst_type in [InstType.CALL, InstType.JMP, InstType.JE, InstType.JNE, InstType.JLE,
                                       InstType.JL, InstType.JGE, InstType.JG, InstType.PUSH, InstType.POP]:
                        raise ValueError(f"Instruction {inst_type.value} requires 1 operand")

        result = Instruction()
        result._inst_type = inst_type
        result._ope1 = ope1
        result._ope2 = ope2
        return result

    def __str__(self):
        result = f"Instruction: {self._inst_type.value}"
        if self._ope1:
            result += f" {self._ope1.original_str}"
        if self._ope2:
            result += f", {self._ope2.original_str}"
        return result

    def __repr__(self):
        return self.__str__()


class InstType(Enum):
    ADD = 'add'
    SUB = 'sub'
    AND = 'and'
    OR = 'or'
    XOR = 'xor'
    TEST = 'test'
    CMP = 'cmp'
    MOV = 'mov'

    CALL = 'call'
    JMP = 'jmp'
    JE = 'je'
    JNE = 'jne'
    JLE = 'jle'
    JL = 'jl'
    JGE = 'jge'
    JG = 'jg'
    PUSH = 'push'
    POP = 'pop'

    RET = 'ret'
