from memory import Register


class ArithmeticLogicUnit:
    def __init__(self, reg: Register):
        self._reg = reg

    def add(self, val_a, val_b):
        val_e = val_a + val_b

        sign_a, sign_b, sign_e = (val_a >> 63) & 1, (val_b >> 63) & 1, (val_e >> 63) & 1
        self._reg.set_flag("cf", (val_e >> 64) == 1)
        self._reg.set_flag("of", sign_a == sign_b and sign_e != sign_a)
        self._reg.set_flag("sf", sign_e == 1)
        self._reg.set_flag("zf", val_e == 0)

        return val_e & 0xFFFFFFFFFFFFFFFF

    def sub(self, val_a, val_b):
        val_e = val_a - val_b

        sign_a, sign_b, sign_e = (val_a >> 63) & 1, (val_b >> 63) & 1, (val_e >> 63) & 1
        self._reg.set_flag("cf", val_a < val_b)
        self._reg.set_flag("of", sign_a != sign_b and sign_e != sign_a)
        self._reg.set_flag("sf", sign_e == 1)
        self._reg.set_flag("zf", val_e == 0)

        return val_e & 0xFFFFFFFFFFFFFFFF

    def bitops(self, val_a, val_b, op):
        val_e = 0
        match op:
            case "and":
                val_e = val_a & val_b
            case "or":
                val_e = val_a | val_b
            case "xor":
                val_e = val_a ^ val_b
            case _:
                raise ValueError("Unknown bit-operation type")

        sign_e = (val_e >> 63) & 1

        self._reg.set_flag("cf", False)
        self._reg.set_flag("of", False)
        self._reg.set_flag("sf", sign_e == 1)
        self._reg.set_flag("zf", val_e == 0)

        return val_e & 0xFFFFFFFFFFFFFFFF
