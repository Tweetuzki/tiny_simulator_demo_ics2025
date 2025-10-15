from arithmetic_logic_unit import ArithmeticLogicUnit
from decoder import Decoder
from inst_fetcher import InstFetcher, Instruction, InstType
from memory import Register, Memory
from operand import Operand


class VirtualMachine:
    def __init__(self, mem_size: int = 1024):
        self.reg = Register()
        self.memory = Memory(mem_size)
        self.fetcher = InstFetcher(self.reg)
        self.alu = ArithmeticLogicUnit(self.reg)
        self.decoder = Decoder(self.reg, self.memory)

        self.reg.set_reg("rsp", mem_size)

    def print_debug(self):
        print("Registers:")
        self.reg.print_debug()
        print('=' * 50)
        print("Memory:")
        self.memory.print_debug()

    def load(self, file):
        self.fetcher.load_instructions(file)

    def execute(self):
        while True:
            try:
                inst = self.fetcher.fetch()
                match inst.get_inst_type():
                    case InstType.ADD:
                        self._execute_add(inst.get_ope1(), inst.get_ope2())
                    case InstType.SUB:
                        self._execute_sub(inst.get_ope1(), inst.get_ope2())
                    case InstType.AND:
                        self._execute_and(inst.get_ope1(), inst.get_ope2())
                    case InstType.OR:
                        self._execute_or(inst.get_ope1(), inst.get_ope2())
                    case InstType.XOR:
                        self._execute_xor(inst.get_ope1(), inst.get_ope2())
                    case InstType.TEST:
                        self._execute_test(inst.get_ope1(), inst.get_ope2())
                    case InstType.CMP:
                        self._execute_cmp(inst.get_ope1(), inst.get_ope2())
                    case InstType.MOV:
                        self._execute_mov(inst.get_ope1(), inst.get_ope2())
                    case InstType.CALL:
                        self._execute_call(inst.get_ope1())
                    case InstType.JMP:
                        self._execute_jmp(inst.get_ope1())
                    case InstType.JE:
                        self._execute_je(inst.get_ope1())
                    case InstType.JNE:
                        self._execute_jne(inst.get_ope1())
                    case InstType.JLE:
                        self._execute_jle(inst.get_ope1())
                    case InstType.JL:
                        self._execute_jl(inst.get_ope1())
                    case InstType.JGE:
                        self._execute_jge(inst.get_ope1())
                    case InstType.JG:
                        self._execute_jg(inst.get_ope1())
                    case InstType.PUSH:
                        self._execute_push(inst.get_ope1())
                    case InstType.POP:
                        self._execute_pop(inst.get_ope1())
                    case InstType.RET:
                        self._execute_ret()
            except EOFError:
                break

    def _execute_add(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_sub(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_and(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_or(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_xor(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_test(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_cmp(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_mov(self, ope1: Operand, ope2: Operand):
        raise NotImplementedError()

    def _execute_call(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jmp(self, ope: Operand):
        raise NotImplementedError()

    def _execute_je(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jne(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jle(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jl(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jge(self, ope: Operand):
        raise NotImplementedError()

    def _execute_jg(self, ope: Operand):
        raise NotImplementedError()

    def _execute_push(self, ope: Operand):
        raise NotImplementedError()

    def _execute_pop(self, ope: Operand):
        raise NotImplementedError()

    def _execute_ret(self):
        raise NotImplementedError()


class VirtualMachineContext:
    def __init__(self, reg, mem):
        self.reg = reg
        self.mem = mem