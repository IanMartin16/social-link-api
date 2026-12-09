import os
from functools import lru_cache
from minio import Minio

@lru_cache(maxsize=1)
def _client() -> Minio:
    return Minio(
        os.environ["STORAGE_ENDPOINT"],          # t3.storageapi.dev (SIN https://)
        access_key=os.environ["STORAGE_ACCESS_KEY"],
        secret_key=os.environ["STORAGE_SECRET_KEY"],
        secure=True,
    )

def _bucket() -> str:
    return os.environ["STORAGE_BUCKET"]

def put_file(object_name: str, source_path: str): _client().fput_object(_bucket(), object_name, source_path)
def get_file(object_name: str, dest_path: str):   _client().fget_object(_bucket(), object_name, dest_path)
def list_objects(prefix: str):                    return _client().list_objects(_bucket(), prefix=prefix, recursive=True)
def remove(object_name: str):                     _client().remove_object(_bucket(), object_name)
def bucket_exists() -> bool:                       return _client().bucket_exists(_bucket())