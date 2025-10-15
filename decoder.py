from memory import Register, Memory
from operand import Operand


class Decoder:
    def __init__(self, reg: Register, mem: Memory):
        self._reg = reg
        self._mem = mem

    def read(self, ope: Operand) -> int:
        match ope.type:
            case "Immediate":
                return int(ope.immediate_value)
            case "Register":
                return self._reg.get_reg(ope.base_reg)
            case "Memory":
                address = self._get_address(ope)
                return self._mem.get_uint64(address)
            case _:
                raise ValueError("Unknown operand type")

    def write(self, ope: Operand, value):
        match ope.type:
            case "Immediate":
                raise ValueError("Cannot write to immediate")
            case "Register":
                self._reg.set_reg(ope.base_reg, value)
            case "Memory":
                address = self._get_address(ope)
                self._mem.set_uint64(address, value)
            case _:
                raise ValueError("Unknown operand type")

    def _get_address(self, ope: Operand) -> int:
        assert ope.type == "Memory"
        match ope.form:
            case "Imm":
                return int(ope.displacement)
            case "(r_a)":
                return self._reg.get_reg(ope.base_reg)
            case "Imm(r_b)":
                return self._reg.get_reg(ope.base_reg) + int(ope.displacement)
            case "(r_b, r_i)":
                return self._reg.get_reg(ope.base_reg) + self._reg.get_reg(ope.index_reg)
            case "Imm(r_b, r_i)":
                return self._reg.get_reg(ope.base_reg) + self._reg.get_reg(ope.index_reg) + int(ope.displacement)
            case "(, r_i, s)":
                return self._reg.get_reg(ope.index_reg) * int(ope.scale)
            case "Imm(, r_i, s)":
                return self._reg.get_reg(ope.index_reg) * int(ope.scale) + int(ope.displacement)
            case "(r_b, r_i, s)":
                return self._reg.get_reg(ope.base_reg) + self._reg.get_reg(ope.index_reg) * int(ope.scale)
            case "Imm(r_b, r_i, s)":
                return self._reg.get_reg(ope.base_reg) + self._reg.get_reg(ope.index_reg) * int(ope.scale) + int(ope.displacement)
            case _:
                raise ValueError("Unknown memory operand form")
