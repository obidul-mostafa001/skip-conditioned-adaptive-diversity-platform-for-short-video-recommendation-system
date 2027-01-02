import subprocess,sys
def test_secure_defaults():
    subprocess.run([sys.executable,"-m","checks.security183"],check=True)
