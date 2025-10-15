import argparse

from virtual_machine import VirtualMachine

def get_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", type=str, help="File path")
    parser.add_argument("-i", "--iterable", action="store_true", help="Iterable version")
    return parser


def main():
    parser = get_parser()
    args = parser.parse_args()
    file = None if args.iterable else args.file

    assert args.file is not None, "Iterative mode not supported yet"

    vm = VirtualMachine(64)
    vm.load(file)

    vm.print_debug()
    inst = vm.fetcher.fetch()
    print(inst)
    vm.print_debug()

    vm.execute()



if __name__ == "__main__":
    main()
