import subprocess,sys

def test_private_library():
    subprocess.run([sys.executable,"-m","checks.library_check"],check=True)
