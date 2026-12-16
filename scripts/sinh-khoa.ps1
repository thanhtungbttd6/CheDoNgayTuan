# Sinh khoá bí mật đồng bộ (32 byte, Base64) cho một Tiểu đoàn. Mọi máy trong Tiểu đoàn dùng chung khoá này.
$b = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Fill($b)
[Convert]::ToBase64String($b)
