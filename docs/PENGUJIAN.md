# Prosedur Pengujian untuk Bab IV

Gunakan prosedur ini agar hasil pada laporan berasal dari pengamatan simulasi,
bukan hanya perkiraan.

## Skenario

1. **Tanpa rintangan:** hapus seluruh model `obstacle_1` sampai `obstacle_4`.
2. **Sedikit rintangan:** aktifkan `obstacle_1` dan `obstacle_2`.
3. **Banyak rintangan:** gunakan world asli dengan empat obstacle.
4. **Jalur sempit:** perkecil jarak dua obstacle hingga sekitar 1 meter.

Jalankan setiap skenario tiga kali dengan posisi awal robot yang sama.

## Data yang dicatat

| Skenario | Ulangan | Tabrakan | Waktu (s) | Respons berbelok | Catatan |
|---|---:|---:|---:|---:|---|
| Tanpa rintangan | 1 |  |  |  |  |
| Sedikit rintangan | 1 |  |  |  |  |
| Banyak rintangan | 1 |  |  |  |  |
| Jalur sempit | 1 |  |  |  |  |

Amati keputusan pengendali melalui:

```bash
ros2 topic echo /cmd_vel
```

Catat tangkapan layar Gazebo untuk setiap skenario. Nilai akhir tabel dan
tangkapan layar tersebut dapat dimasukkan ke subbab 4.2 dan 4.3 laporan.

