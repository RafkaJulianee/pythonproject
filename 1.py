nama = input("Masukan Nama Anda: ")
kelas = input("Berada di kelas: ")

print(f"Haloo, {nama}")
print(f"Anda Berada di kelas: {kelas}")

nilai = int(input("Masukan Nilai Anda: "))
mapel = input("Mata Pelajaran: ")

print(f"Nilai Anda: {nilai} untuk mapel {mapel}")
if nilai >= 80:
    print("Selamat Anda Lolos!")
else:
    print("Maaf, Anda Gagal.")
