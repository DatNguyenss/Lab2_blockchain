# OFFLINE_TEST

`conftest.py` sinh khóa scalar 1/2/3 **chỉ trong test cô lập**, serialize funding
transaction nhất quán rồi tính TXID. Đây là khóa công khai, tuyệt đối không funding.
Không có TXID công khai hay ảnh minh chứng testnet trong thư mục này.
Unit tests tự chặn mọi HTTP chưa mock.
