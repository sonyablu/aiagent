from functions.write_file import write_file

print("Result for 'lorem.txt' file:")
print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
print("Result for 'pkg/morelorem.txt' file:")
print(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
print("Result for '/tmp/test.txt' file:")
print(write_file("calculator", "/tmp/test.txt", "this should not be allowed"))