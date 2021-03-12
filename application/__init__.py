from flask import Flask
from config import Config
from google.cloud import ndb

app = Flask(__name__)
app.config.from_object(Config)

client = ndb.Client()

from application import routes