import os

class Config:
    #code based on random standards for python.
    #this just gets the variables from the system environment because thats better apparently
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-privacy-key')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'slinky_user')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'some_password')
    DB_NAME = os.environ.get('DB_NAME', 'slinky_db')
