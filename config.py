import os

class Config(object):
    SECRET_KEY = os.environ.get('SECRET_KEY') or b'5G\xfb\xecZ/\x18\x82\xeb\x8bc\xe3\xceaB\x11'
    #os.environ["GOOGLE_APPLICATION_CREDENTIALS"]="E:\Griffith\CPA\gpuinfo-c95b2edfc385.json"
    