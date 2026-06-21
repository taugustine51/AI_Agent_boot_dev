from functions.get_writing_file import write_file


def run_test():
    print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
    print()
    print(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
    print()
    print(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))
    print()

if __name__ == "__main__":
    run_test()