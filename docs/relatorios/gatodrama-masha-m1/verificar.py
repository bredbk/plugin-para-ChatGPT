from pathlib import Path
import hashlib
for line in Path("pesos.sha256").read_text().splitlines():
 h,n=line.split()
 with open(n,"rb") as f:
  if hashlib.file_digest(f,"sha256").hexdigest()!=h: raise ValueError(n)
 print("OK",n)
