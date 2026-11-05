"""Tải đúng 1 file trong gói export template (~1GB) bằng HTTP Range — không tải cả gói.
Dùng: python3 fetch_template.py <url .tpz> <đường dẫn trong zip> <file ra>"""
import io, sys, urllib.request, zipfile

class RemoteFile(io.RawIOBase):
    def __init__(self, url):
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req) as r:
            self.url = r.geturl()  # theo redirect của GitHub
            self.size = int(r.headers["Content-Length"])
        self.pos = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b""
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req) as r:
            data = r.read()
        self.pos += len(data)
        return data
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)

url, member, out = sys.argv[1:4]
# đọc theo khối lớn để ít request
with zipfile.ZipFile(io.BufferedReader(RemoteFile(url), buffer_size=4 << 20)) as z:
    with z.open(member) as src, open(out, "wb") as dst:
        while chunk := src.read(4 << 20):
            dst.write(chunk)
print("ok", member, "->", out)
