from inst_fetcher import InstFetcher, Instruction, InstType
from memory import Register, Memory


class VirtualMachine:
    def __init__(self, mem_size: int = 1024):
        self.reg = Register()
        self.memory = Memory(mem_size)
        self.fetcher = InstFetcher(self.reg)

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
                        self._execute_add(inst)
                    case InstType.SUB:
                        self._execute_sub(inst)
                    case InstType.AND:
                        self._execute_and(inst)
                    case InstType.OR:
                        self._execute_or(inst)
                    case InstType.XOR:
                        self._execute_xor(inst)
                    case InstType.TEST:
                        self._execute_test(inst)
                    case InstType.CMP:
                        self._execute_cmp(inst)
                    case InstType.MOV:
                        self._execute_mov(inst)
                    case InstType.JMP:
                        self._execute_jmp(inst)
                    case InstType.JE:
                        self._execute_je(inst)
                    case InstType.JNE:
                        self._execute_jne(inst)
                    case InstType.JLE:
                        self._execute_jle(inst)
                    case InstType.JL:
                        self._execute_jl(inst)
                    case InstType.JGE:
                        self._execute_jge(inst)
                    case InstType.JG:
                        self._execute_jg(inst)
                    case InstType.RET:
                        self._execute_ret(inst)
            except EOFError:
                break

    def _execute_add(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.ADD
        raise NotImplementedError()

    def _execute_sub(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.SUB
        raise NotImplementedError()

    def _execute_and(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.AND
        raise NotImplementedError()

    def _execute_or(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.OR
        raise NotImplementedError()

    def _execute_xor(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.XOR
        raise NotImplementedError()

    def _execute_test(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.TEST
        raise NotImplementedError()

    def _execute_cmp(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.CMP
        raise NotImplementedError()

    def _execute_mov(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.MOV
        raise NotImplementedError()

    def _execute_jmp(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JMP
        raise NotImplementedError()

    def _execute_je(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JE
        raise NotImplementedError()

    def _execute_jne(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JNE
        raise NotImplementedError()

    def _execute_jle(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JLE
        raise NotImplementedError()

    def _execute_jl(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JL
        raise NotImplementedError()

    def _execute_jge(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JGE
        raise NotImplementedError()

    def _execute_jg(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.JG
        raise NotImplementedError()

    def _execute_ret(self, inst: Instruction):
        assert inst.get_inst_type() == InstType.RET
        raise NotImplementedError()


class VirtualMachineContext:
    def __init__(self, reg, mem):
        self.reg = reg
        self.mem = mem