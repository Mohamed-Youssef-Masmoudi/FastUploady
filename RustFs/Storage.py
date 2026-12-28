import boto3
from boto3 import Session
from botocore.exceptions import ClientError
from typing import TYPE_CHECKING, BinaryIO, Optional
from .RustfsSetting import settings
if TYPE_CHECKING:
    from mypy_boto3_s3.client import S3Client
class Storage:
    def __init__(self):
        self.session:Optional[Session]=None
        self.client:Optional["S3Client"]=None
    def check(self):
        if self.client is None:
            raise RuntimeError("No client available")
        return self.client
    def connect(self):

        self.session=Session(
            aws_access_key_id=settings.ACCESS_KEY.get_secret_value(),
            aws_secret_access_key=settings.SECRET_KEY.get_secret_value(),
            region_name=settings.REGION,


        )
        self.client=self.session.client(
            service_name="s3",
            endpoint_url=settings.URL
        )

    def createBucket(self,bucket_name:str):
        client =self.check()
        try:
            client.head_bucket(Bucket=bucket_name)
        except ClientError as e:
            if e.response["Error"]["Code"] in ("404", "NoSuchBucket"):
                client.create_bucket(Bucket=bucket_name)
            else:
                raise
    def UploadMedia(self,obj:BinaryIO,bucket:str,filename:str,content_type):
        client= self.check()
        extra = {"ContentType": content_type} if content_type else None
        client.upload_fileobj(
            Fileobj=obj,
            Bucket=bucket,
            Key=filename,
            ExtraArgs=extra
        )

    def deleteMedia(self,bucket:str,filename:str):
        client=self.check()
        client.delete_object(
            Bucket=bucket,
            Key=filename
        )
    def Get_Media(self,bucket,filename):
        client=self.check()
        return client.get_object(
            Bucket=bucket,
            Key=filename
        )
    def presigned_URL_PUT(self,bucket:str,obj_key:str,content_type:str,expr:int=300):
        client=self.check()
        return client.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket":bucket,
                "Key":obj_key,
                "ContentType":content_type
            },
            ExpiresIn=expr
        )


    def presigned_URL_GET(self,bucket:str,obj_key:str,expr:int=300):
        client=self.check()
        return client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": bucket,
                "Key": obj_key,

            },
            ExpiresIn=expr
        )

    def head_media(self, bucket: str, key: str):
        return self.check().head_object(Bucket=bucket, Key=key)

    def read_first_bytes(self, bucket: str, key: str, n: int = 2048) -> bytes:
        obj = self.check().get_object(Bucket=bucket, Key=key, Range=f"bytes=0-{n - 1}")
        return obj["Body"].read()
    def disconnect(self):
        if self.client is not None :
            self.client.close()
        self.client = None
        self.session = None