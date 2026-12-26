from storage import delete_file, read_file, save_file

key = "test/hello.txt"

save_file(key, b"Hello from Python!", "text/plain")
print("Saved")

print("Read back:", read_file(key))

input("Look in the S3 website now, then press Enter to delete it... ")
delete_file(key)
print("Deleted")