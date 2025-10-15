class Memory:
    def __init__(self, size=1024):
        self._size = size
        self._memory = [0x00] * size

    def get_uint64(self, index):
        result = 0x00
        for k, v in enumerate(self._memory[index:index+8]):
            result |= v << (k * 4)
        return result

    def set_uint64(self, index, value):
        for k in range(index, index+8):
            self._memory[k] = (value >> (k * 4)) & 0xFF

    def print_debug(self, left=0, right=None):
        if right is None:
            right = self._size

        left = max(left &~ 7, 0)
        right = min(right &~ 7, self._size)

        for k in range(left, right, 8):
            addr = f"0x{k:02X}:"
            values = []
            for i in range(8):
                values.append(f"0x{self._memory[k + i]:02X}")
            line = addr + "\t" + "\t".join(values)
            print(line)


class Register:
    def __init__(self):
        self._regs = {
            "rax": 0,
            "rbx": 0,
            "rcx": 0,
            "rdx": 0,
            "rsi": 0,
            "rdi": 0,
            "r8": 0,
            "r9": 0,
            "r10": 0,
            "r11": 0,
            "r12": 0,
            "r13": 0,
            "r14": 0,
            "r15": 0,

            "rsp": 0,
            "rbp": 0,
            "rip": 0,

            # Assume rflags use least 4-bit to store
            #       zf | sf | of | cf, respectively.
            "rflags": 0,
        }

    def get_reg(self, index):
        if index.startswith('%'):
            index = index[1:]
        assert index != "rflags", "Cannot use rflags explicitly"
        return self._regs[index]

    def set_reg(self, index, value):
        if index.startswith('%'):
            index = index[1:]
        assert index != "rflags", "Cannot use rflags explicitly"
        self._regs[index] = value

    def get_flag(self, index):
        rflags = self.get_reg("rflags")
        match index:
            case "cf":
                return (rflags & 1) != 0
            case "of":
                return (rflags & 2) != 0
            case "sf":
                return (rflags & 4) != 0
            case "zf":
                return (rflags & 8) != 0
            case _:
                raise ValueError("Invalid flag")

    def set_flag(self, index, true = True):
        rflags = self.get_reg("rflags")
        match index:
            case "cf":
                if true:
                    rflags |= 1
                else:
                    rflags &= ~1
            case "of":
                if true:
                    rflags |= 2
                else:
                    rflags &= ~2
            case "sf":
                if true:
                    rflags |= 4
                else:
                    rflags &= ~4
            case "zf":
                if true:
                    rflags |= 8
                else:
                    rflags &= ~8
        self.set_reg("rflags", rflags)

    def print_debug(self):
        for k, v in self._regs.items():
            print(f"{k}:\t0x{v:016X}")