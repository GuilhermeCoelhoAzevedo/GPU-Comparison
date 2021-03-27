#import os

class Config(object):
    SECRET_KEY = os.environ.get('SECRET_KEY') or "secret_string"
    #os.environ["GOOGLE_APPLICATION_CREDENTIALS"]="E:\Griffith\CPA\gpuinfo-c95b2edfc385.json"
    